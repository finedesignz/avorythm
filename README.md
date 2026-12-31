# Stream2Heart

Live translation and dubbing for browser and desktop audio. This fork is becoming a Chrome
extension that dubs jw.org videos; see [the plan](.planning/ROADMAP.md).

Based on [Avorythm](https://github.com/msmahdinejad/avorythm) by Mohammad Saleh Mahdinejad, under the [MIT license](LICENSE).

## Current state

The code still behaves like the original: a standalone browser extension (`extension/`) and a
desktop app (`src/avorythm/`), both using your own API keys. Neither does cloned-voice dubbing yet.

## Install the extension

Open `chrome://extensions`, enable **Developer mode**, choose **Load unpacked** and select
`extension/`. See the [user guide](docs/HELP.md) and [installation guide](docs/INSTALLATION.md).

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
