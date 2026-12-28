"""Links, the sites Twitch is told about, following and leaving channels, the conditions."""
import json
import re
import sys
import types
from pathlib import Path

import pytest
from ovos_bus_client.message import Message
from ovos_media_provider_tv.provider import fits
from ovos_utils.fakebus import FakeBus

from ovos_tv_provider_twitch import SITES, TwitchProvider, address, link_of, site_of

ROOT = Path(__file__).resolve().parents[1]
LANGS = sorted(p.name for p in (ROOT / "locale").iterdir())


@pytest.fixture
def tv():
    p = TwitchProvider(bus=FakeBus(), settings={})
    yield p
    p.shutdown()


def ask(tv, name, /, **data):
    answers = []
    tv.bus.on(f"ovos.tv.twitch.{name}.response", lambda m: answers.append(m.data))
    tv.bus.emit(Message(f"ovos.tv.twitch.{name}", data))
    return answers[0]


@pytest.mark.parametrize("text, found", [
    ("NASA", ("channel", "nasa")), ("@nasa", ("channel", "nasa")), ("https://www.twitch.tv/NASA?x=1", ("channel", "nasa")), ("twitch.tv/nasa/videos", ("channel", "nasa")),
    ("https://m.twitch.tv/nasa/", ("channel", "nasa")), ("https://www.twitch.tv/videos/2345678901?t=1h", ("video", "2345678901")),
    ("https://www.twitch.tv/collections/abcDEF123_-x", ("collection", "abcDEF123_-x")), ("https://twitch.tv.example.org/nasa", None), ("https://www.twitch.tv/directory", None),
    ("https://www.twitch.tv/", None), ("two words", None), ('na"sa', None), ("ab", None), ("", None), (None, None)])
def test_links(text, found):
    assert link_of(text) == found


@pytest.mark.parametrize("text, site", [
    ("https://House.example.org/emkay/", "house.example.org"), ("house.example.org:443", "house.example.org"), ("emkay-home", "emkay-home"), ("https://house.example.org:8443", None),
    ("192.168.1.10", None), ("http://192.168.1.10:8123/", None), ("a&parent=b", None), ("", None), (None, None)])
def test_the_sites_twitch_takes(text, site):
    assert site_of(text) == site


def test_the_players_address():
    assert address("channel", "nasa", ["a.org", "b.org"]) == "https://player.twitch.tv/?channel=nasa&autoplay=true&muted=false&parent=a.org&parent=b.org"
    assert "?video=v2345678901&" in address("video", "2345678901", []) and "?collection=abc&" in address("collection", "abc", [])


def test_followed_and_left(tv):
    assert tv.channels("en-US", "US") == []
    assert ask(tv, "add", link="https://www.twitch.tv/nasa", name=" Space  live") == {"added": "Space live"}
    channel = tv.channels("en-US", "US")[0]
    assert not fits(channel) and channel.says == ["space live"] and channel.site == "https://www.twitch.tv/nasa" and all(f"&parent={s}" in channel.url for s in SITES)
    assert ask(tv, "says", id=channel.id, says="Rummet, rummet,NASA") == {"saved": True} and ask(tv, "list")["items"][0]["says"] == "rummet, nasa"
    assert tv.channels("da-DK", "DK")[0].says == ["space live", "rummet", "nasa"]
    assert ask(tv, "add", link="nasa", name="Again") == {"error": "tv_twitch.there"} and "error" in ask(tv, "says", id="nobody", says="x")
    assert ask(tv, "remove", id=channel.id) == {"removed": True} and tv.channels("en-US", "US") == []


def test_what_goes_wrong_is_said(tv):
    assert ask(tv, "add", link="https://example.org", name="x") == {"error": "tv_twitch.bad"} and tv._add({"link": "nasa", "name": " "}) == {"error": "tv_twitch.no_name"}


def test_where_else_it_is_shown(tv, monkeypatch):
    ask(tv, "add", link="nasa", name="NASA")
    assert ask(tv, "save", site="https://house.example.org/, ha.example.org") == {"saved": True} and ask(tv, "settings") == {"site": "house.example.org, ha.example.org"}
    assert tv.channels("en-US", "US")[0].url.endswith("&parent=house.example.org&parent=ha.example.org")
    assert ask(tv, "save", site="192.168.1.10") == {"error": "tv_twitch.site_bad"} and ask(tv, "settings") == {"site": "house.example.org, ha.example.org"}
    assert ask(tv, "save", site="") == {"saved": True} and tv.settings["sites"] == []
    monkeypatch.setitem(sys.modules, "js", types.SimpleNamespace(location=types.SimpleNamespace(hostname="my.example.org")))
    assert tv.channels("en-US", "US")[0].url.endswith("&parent=my.example.org")          # Emkay in a browser knows where it is


def test_the_conditions():
    assert sorted(TwitchProvider.terms) == LANGS and all("13" in t and "Twitch Developer Services Agreement" in t for t in TwitchProvider.terms.values())


@pytest.mark.parametrize("lang", LANGS)
def test_texts(lang):
    page = (ROOT / "controlpanel.json").read_text(encoding="utf-8") + (ROOT / "__init__.py").read_text(encoding="utf-8")
    assert set(re.findall(r'"(tv_twitch\.\w+)"', page)) == set(json.loads((ROOT / "locale" / lang / "controlpanel.json").read_text(encoding="utf-8")))
