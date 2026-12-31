# Stream2Heart

Live translation and dubbing for browser and desktop audio. This fork is becoming a Chrome
extension that dubs jw.org videos; see [the plan](.planning/ROADMAP.md).

Based on [Avorythm](https://github.com/msmahdinejad/avorythm) by Mohammad Saleh Mahdinejad, under the [MIT license](LICENSE).

## Current state

On-page mode dubs a tab's audio into English with a ready-made voice, using a helper that runs on
your computer. No sign-in or API key, and audio is not sent anywhere. Original-language subtitles are
not available in this mode, and other extensions on this computer could also use the helper. It expects Spanish; add
`--language auto` for other languages (slower), or `--model medium` for a more accurate but slower
translation. If the computer cannot keep up, the dub falls behind and skips stretches. Voice cloning and sync to the picture are not built.

## Use it

1. Start the helper: `powershell -ExecutionPolicy Bypass -File scripts/start-helper.ps1`
   (Python 3.12; the first run downloads about 2 GB). Leave the window open.
2. Open `chrome://extensions`, enable **Developer mode**, choose **Load unpacked** and select
   `extension/`.
3. Play a video, open the extension and press **Start translating**.

The [user guide](docs/HELP.md) still describes the original Gemini-based modes.

## Development

Requirements: Python 3.12, Node.js 20+, and FFmpeg for Media Studio.

```sh
python -m pip install -e ".[dev,build]"
python -m pytest -q
python -m ruff check src tests scripts
python -m mypy src
node --test tests/*.test.mjs
```

[Architecture](ARCHITECTURE.md) · [Contributing](CONTRIBUTING.md) · [Privacy](PRIVACY.md) ·
[Security](SECURITY.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)
