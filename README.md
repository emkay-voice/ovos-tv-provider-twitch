# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-tv-provider-twitch/main/icon.png' card_color='#7E57C2' width='50' height='50' style='vertical-align:bottom'/> Twitch on TV

Follow a Twitch channel as a television channel, live, and change channel by voice. A provider for
[ovos-media-provider-tv](https://github.com/emkay-voice/ovos-media-provider-tv). Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS with a screen
that shows web pages, on the addresses Twitch accepts (see below).

"Play …" works with that alone. [ovos-skill-tv](https://github.com/emkay-voice/ovos-skill-tv) adds the rest of a television: "show …", "next channel", what is on, and other rooms.

This is an alpha.

**It needs a screen that leaves the player free.** Twitch doesn't start by itself with anything at all over it, so it takes
[ovos-gui-web](https://github.com/emkay-voice/ovos-gui-web) v0.2.0a89 or newer. On an older one, press the player's play button.

## Turn it on

It is off until you have read Twitch's conditions and turned it on in the control panel (Television). In short: only Twitch's own player,
with its adverts and nothing on top; you must be at least 13; and not for something made for children.

## Follow a channel

There are no channels to begin with. Add them in the control panel (Twitch on TV) with the name you want to say:

| Link | You get |
|---|---|
| a channel: `twitch.tv/name`, or just the name | what it sends live. When it doesn't, the player says so |
| a past broadcast: `twitch.tv/videos/…` | that one |
| a collection: `twitch.tv/collections/…` | the collection |

Then say "show *name*", "next channel" or "stop". Many names on Twitch are hard to say or to hear, so give the channel a name that is easy
in your language. You can also write what else it can be called.

## Where it can be shown

Twitch's player must be told which site it is on, and shows nothing anywhere else. It takes only a name with https, or the device itself:

| Where you see Emkay | Twitch |
|---|---|
| app.emkay.ai in a browser | yes |
| a device's own screen (`localhost`) | yes |
| your own address with https, as `https://house.example.org` | yes, when you write it in the control panel |
| a bare number, as `192.168.1.10`, or an address with a port, as `:8123` | no, Twitch refuses it |

Is Emkay inside another page, as Home Assistant? Then that page's address must be there too.

## What Twitch says

Read on 27 December 2026. This is our reading, not legal advice.

- The [Developer Services Agreement](https://legal.twitch.com/en/legal/developer-agreement), Schedule 1, invites others to use the player.
  Twitch's videos may not be shown in any other. The player and its adverts may not be changed, limited or covered. It may not be used on
  sites for children under 13, or to sell a product with somebody's channel without their leave.
- The [Terms of Service](https://legal.twitch.com/en/legal/terms-of-service/) ask that whoever uses Twitch is at least 13, or older where the law says so.
- The [player's own rules](https://dev.twitch.tv/docs/embed/video-and-clips/) ask for at least 400 × 300 pixels.

So

- **You change channel by voice**, since the television's own buttons can't be on top of the player.
- **It stays on this screen.** The player is a web page, so it can't be sent to a television in another room as an ordinary stream can.
- **A phone held upright may be too narrow** for the player. Turn it on its side.
- **Emkay doesn't ask Twitch who is live.** That takes a registered key.

## Without the control panel

This provider is turned on in the television's settings,
`~/.config/mycroft/media_providers/tv.json`, by its name `twitch` in `accepted`.

First read [What Twitch says](#what-twitch-says) above, with links to its conditions. You must be at least 13. Turning it on
means you have read and accept them:

```json
{
  "accepted": ["twitch"]
}
```

Make the file if it isn't there. If it is, add your line inside its `{ }` and keep the rest. If there already is
an `accepted`, add the name to its list. Restart OpenVoiceOS afterwards. Take the name out of the list to turn it off again.

Its settings are in the same file, under `providers` → `twitch`:

| Setting | Default | What it does |
|---|---|---|
| `channels` | `[]` | The channels you follow: `{"id": …, "name": …, "kind": …, "tw": …}`. `id` is a short name of your own, different for each, and `name` is what you say. `kind` is `"channel"`, `"video"` or `"collection"`, and `tw` is what the link calls it, in small letters for a channel. `says` is a list of what else it may be called, and can be left out |
| `sites` | `[]` | Up to five other addresses you see Emkay at, without `https://`: `"house.example.org"` |

For example, to follow NASA:

```json
{
  "providers": {
    "twitch": {
      "channels": [
        {
          "id": "nasa",
          "name": "NASA",
          "kind": "channel",
          "tw": "nasa"
        }
      ]
    }
  }
}
```

If there already is a `providers` part, put this provider's part inside it. Restart OpenVoiceOS afterwards.

## Privacy

Twitch sees the device's internet address and what is played, and may set cookies. Nothing is asked before you turn on a channel. When Emkay
keeps to the device ("local only"), the television stays off.

## Languages

The control panel's page and the conditions are in the same 14 languages as the television. Everything except English and Danish is machine
translated and not checked by native speakers – corrections are very welcome.

## Tags

#television #twitch #live #video #emkay

## Questions and ideas

Ask or share an idea in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-tv-provider-twitch/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen. That is the provider; what is sent
belongs to those who send it. It is not made by or connected with Twitch, whose name is only used to say what it works with.
