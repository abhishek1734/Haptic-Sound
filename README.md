# Haptic Sounds

[Listen to the library](https://haptic-sound.vercel.app/#library) · [Browse 247 WAVs](sounds/) · [Sound catalogue](sounds.json) · [Licence](LICENSE.md)

UI sound effects for 16 interaction categories. Free for personal, commercial and client projects with **visible, linked credit**.

## Use with an AI coding agent

Give an agent that can read public GitHub repositories this URL and tell it which interactions you want to hear.

> Use https://github.com/abhishek1734/Haptic-Sound for button clicks and successful form submissions. Read AGENTS.md and LICENSE.md, install the selected sounds locally and add the required credit.

Agents should start with [AGENTS.md](AGENTS.md). No package or API key is needed.

## Pick individual sounds

Read [sounds.json](sounds.json). Each entry includes a stable three-digit code, name, category, suggested use, duration in milliseconds, repository path, download URL and SHA-256 checksum. For example, use 001 for a soft click, 017 and 018 for toggle states, or 108 for subtle success.

Download only the files you need into your project's static assets. See the [working HTML example](examples/index.html) for playback and a mute control. Serve the repository root with `python -m http.server 8000` and visit `/examples/` to try it.

## Required credit

Sound effects by [Haptic Sounds](https://haptic-sound.vercel.app/)

Place this once in the published interface, for example in the footer.

```html
Sound effects by <a href="https://haptic-sound.vercel.app/">Haptic Sounds</a>
```

See the [sound licence](LICENSE.md) for permitted placements and restrictions. No standalone resale or redistribution as a sound library. The separate music track and site code are outside this licence.

## Maintaining the collection

Run `python source/build.py` to rebuild the site, catalogue and ZIP from the checked-in sounds and metadata. See [source notes](source/README.txt) for synthesis.
