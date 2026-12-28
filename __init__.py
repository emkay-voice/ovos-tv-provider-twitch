# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Twitch channels as television channels for ovos-media-provider-tv, live. In Twitch's own player, as Twitch offers it for other pages;
nothing is on top of it or taken out. Off until the user has read Twitch's conditions (`terms`). See README.md."""
import json
import re
from pathlib import Path

from ovos_media_provider_tv.own import slug
from ovos_media_provider_tv.provider import PLAYER, Channel, TVProvider

BUS = "ovos.tv.twitch."
PLAYER_PAGE = "https://player.twitch.tv/"
#: Twitch's player must be told which sites it is shown on ("parent"), and shows nothing on others. Emkay's own, and the
#: device's own screen
SITES = ("app.emkay.ai", "emkay.ai", "localhost", "127.0.0.1")
_SITE = r"(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)*[a-z0-9](?:[a-z0-9-]*[a-z0-9])?"
#: so many names a channel may have: the device has to learn each of them in every sentence
NAMES_MOST = 6


def link_of(text):
    """What a link is: ("channel", "nasa"), ("video", "123…"), ("collection", "…") or None. A name alone is a channel."""
    text = (text or "").strip()
    m = re.fullmatch(r"(?:https?://)?(?:(?:www|m|go)\.)?twitch\.tv/([^\s?#]*)(?:[?#]\S*)?", text, re.I)
    path = m[1].strip("/") if m else text.lstrip("@")
    for kind, of in (("video", r"videos/(\d{6,14})"), ("collection", r"collections/([A-Za-z0-9_-]{8,40})")):
        found = re.fullmatch(of, path)
        if found:
            return kind, found[1]
    name = re.fullmatch(r"(\w{3,25})(?:/(?:videos|about|schedule|home))?" if m else r"(\w{3,25})", path, re.ASCII)
    return ("channel", name[1].lower()) if name and name[1].lower() not in ("videos", "collections", "directory", "settings") else None


def site_of(text):
    """The name of the site in an address, "house.example.org", or None when Twitch can't be shown there: it takes no bare numbers
    (192.168.1.10) and no port of its own (:8443)."""
    m = re.fullmatch(rf"(?:https?://)?({_SITE})(?::(\d+))?(?:/\S*)?", (text or "").strip().lower())
    if not m or m[2] not in (None, "443") or re.fullmatch(r"[\d.]+", m[1]):
        return None
    return m[1]


def shown_on():
    """In Emkay in a browser: the site it is on. Elsewhere it isn't known."""
    try:
        from js import location
        return site_of(str(location.hostname))
    except Exception:  # noqa: BLE001 - not in a browser
        return None


def address(kind, id_, sites):
    """The player's address. Everything in it has been through link_of and site_of."""
    return f"{PLAYER_PAGE}?{kind}={'v' if kind == 'video' else ''}{id_}&autoplay=true&muted=false" + "".join(f"&parent={s}" for s in sites)


def said(name):
    return " ".join(re.findall(r"[^\W_]+", name.lower().replace("'", "").replace("’", "")))


class TwitchProvider(TVProvider):
    """Settings: "channels" ({"id", "name", "kind", "tw", "says"}) and "sites" (where else the television is shown)."""

    name = "twitch"
    title = "Twitch"
    terms = json.loads((Path(__file__).parent / "terms.json").read_text(encoding="utf-8"))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._heard = []
        for name, handler in (("list", self.panel_list), ("add", self.panel_add), ("remove", self.panel_remove),
                              ("says", self.panel_says), ("settings", self.panel_settings), ("save", self.panel_save)):
            if self.bus:
                self.bus.on(BUS + name, handler)
                self._heard.append((BUS + name, handler))

    def shutdown(self):
        for name, handler in self._heard:
            self.bus.remove(name, handler)
        self._heard = []

    def _mine(self):
        return self.settings.get("channels") or []

    def _sites(self):
        return list(dict.fromkeys(filter(None, [*SITES, shown_on(), *(self.settings.get("sites") or [])])))

    def channels(self, lang, country):
        out, sites, taken = [], self._sites(), {said(c["name"]) for c in self._mine()}
        for c in self._mine():
            more = [n for n in c.get("says") or [] if n not in taken]             # one channel each, the first followed
            taken.update(more)
            out.append(Channel(id=c["id"], name=c["name"], kind=PLAYER, sender="Twitch",
                               why="Shown in the player Twitch offers for other pages; the user chose the channel and has read the conditions",
                               says=[said(c["name"]), *more], url=address(c["kind"], c["tw"], sites),
                               site="https://www.twitch.tv/" + {"channel": "", "video": "videos/", "collection": "collections/"}[c["kind"]] + c["tw"]))
        return out

    # -- its page in the control panel --------------------------------------------------

    def _new(self):
        self.save()
        self.changed()

    def panel_list(self, message):
        self.bus.emit(message.response({"items": [{"id": c["id"], "name": c["name"], "says": ", ".join(c.get("says") or [])} for c in self._mine()]}))

    def panel_add(self, message):
        self.bus.emit(message.response(self._add(message.data or {})))

    def _add(self, data):
        found, name = link_of(data.get("link")), " ".join((data.get("name") or "").split())[:80]
        if not found:
            return {"error": "tv_twitch.bad"}
        if not said(name):
            return {"error": "tv_twitch.no_name"}
        if any((c["kind"], c["tw"]) == found for c in self._mine()):
            return {"error": "tv_twitch.there"}
        self.settings["channels"] = self._mine() + [{"id": slug(name, {c["id"] for c in self._mine()}), "name": name, "kind": found[0], "tw": found[1]}]
        self._new()
        return {"added": name}

    def panel_remove(self, message):
        gone = (message.data or {}).get("id")
        left = [c for c in self._mine() if c["id"] != gone]
        self.bus.emit(message.response({"removed": len(left) < len(self._mine())}))
        self.settings["channels"] = left
        self._new()

    def panel_says(self, message):
        """What else a channel can be called, with commas between them."""
        data = message.data or {}
        words = list(dict.fromkeys(filter(None, (said(w) for w in str(data.get("says") or "").split(",")))))
        mine = [dict(c) for c in self._mine()]
        found = next((c for c in mine if c["id"] == data.get("id")), None)
        if not found:
            self.bus.emit(message.response({"error": "tv_twitch.bad"}))
            return
        found["says"] = [w for w in words if w != said(found["name"])][:NAMES_MOST - 1]
        self.settings["channels"] = mine
        self._new()
        self.bus.emit(message.response({"saved": True}))

    def panel_settings(self, message):
        self.bus.emit(message.response({"site": ", ".join(self.settings.get("sites") or [])}))

    def panel_save(self, message):
        asked = [a for a in re.split(r"[,\s]+", str((message.data or {}).get("site") or "")) if a]
        sites = [site_of(a) for a in asked]
        if None in sites:
            self.bus.emit(message.response({"error": "tv_twitch.site_bad"}))
            return
        self.settings["sites"] = sites[:5]
        self._new()
        self.bus.emit(message.response({"saved": True}))
