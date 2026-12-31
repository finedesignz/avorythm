# Technology Stack

**Analysis Date:** 2026-12-31

## Languages

**Primary:**
- JavaScript (ES modules, browser runtime) - the Chrome extension, `extension/*.js` and `extension/*.mjs`. Loaded directly by Chrome with no bundler or transpile step.
- Python 3.11 to 3.13 - the desktop application, `src/avorythm/*.py` (`requires-python` in `pyproject.toml`).

**Secondary:**
- HTML/CSS - extension pages `extension/popup.html`, `extension/options.html`, `extension/player.html` with `extension/*.css`; desktop UI `src/avorythm/static/` (`index.html`, `app.js`, `styles.css`, `help.*`, `subtitle-window.*`).
- Node.js ESM scripts - build/QA tooling under `scripts/*.mjs` and `site/*.mjs` (for example `scripts/publish-webstore.mjs`, `scripts/check_i18n.mjs`, `site/build.mjs`).
- PowerShell - packaging and dev helpers `scripts/build.ps1`, `scripts/package-extension.ps1`, `scripts/dev.ps1`, `scripts/install-extension.ps1`.
- JSON - localization `localization/*.json` (ar, de, en, fr, it, ru; not read by the UI) and Chrome locale bundles `extension/_locales/*/messages.json` (51 locales).

## Runtime

**Extension (browser):**
- Chrome Manifest V3, minimum Chrome 116 (`extension/manifest.json`: `"manifest_version": 3`, `"minimum_chrome_version": "116"`).
- Background is an ES-module service worker: `"background": {"service_worker": "background.js", "type": "module"}`.
- Extension pages run under `"content_security_policy": {"extension_pages": "script-src 'self'; object-src 'self'"}`, so no inline scripts.
- Offscreen document (`extension/offscreen.html`, script `extension/offscreen.js`) performs audio capture and all provider network I/O.
- Chrome APIs used: `tabCapture`, `offscreen`, `storage` (local and session), `scripting`, `tabs`, `downloads` (optional), `permissions`, `runtime.getContexts`, `audioWorklet`, `MediaRecorder`, `MediaSource`, OPFS (`capture-store-worker.js`).

**Desktop (Python):**
- CPython 3.11 to 3.13 (`pyproject.toml`: `requires-python = ">=3.11,<3.14"`). Ruff target `py311`; mypy `python_version = "3.11"`.
- Local server: FastAPI + uvicorn (`src/avorythm/api.py`, `src/avorythm/__main__.py`).
- Native window: `pywebview==6.2.1` (Qt backend on Linux via `pywebview[qt]`).
- Audio I/O: `PyAudioWPatch==0.2.12.9` on Windows, `sounddevice==0.5.6` elsewhere; `numpy==2.4.6`.

**Node (CI and scripts):**
- Node 22 (`.github/workflows/ci.yml`, `actions/setup-node@v7` with `node-version: "22"`).

**Package managers:**
- Python: pip, editable install `python -m pip install -e ".[dev]"` (`.github/workflows/ci.yml`). Lockfile: not detected (dependencies are pinned exactly in `pyproject.toml`).
- Node/JS: no `package.json` at repo root; no npm dependencies are declared. Extension has zero third-party runtime JS dependencies (fonts are bundled as `extension/assets/vazirmatn-*.woff2`).

## Frameworks

**Core:**
- Chrome Extension MV3 platform - extension shell (`extension/manifest.json`).
- FastAPI `0.165.0` - desktop HTTP API (`pyproject.toml`, `src/avorythm/api.py`).
- `google-genai==3.6.1` - Gemini SDK used by the desktop app (`src/avorythm/gemini.py`: `genai.Client(...)` at lines 180 and 409).
- `httpx==0.29.0` - desktop HTTP client, Groq calls (`src/avorythm/groq.py`, `httpx.AsyncClient` at line 78).
- `pywebview==6.2.1` - desktop window shell (`src/avorythm/__main__.py`).

**Testing:**
- pytest `9.2.0`, pytest-asyncio `1.5.0` - Python tests in `tests/test_*.py` (`pyproject.toml` `[tool.pytest.ini_options]`, `testpaths = ["tests"]`, `asyncio_mode = "auto"`).
- Node built-in test style - JavaScript tests in `tests/*.test.mjs` (for example `tests/precise-pipeline.test.mjs`, `tests/credentials.test.mjs`, `tests/background.test.mjs`). The runner invocation is not declared in a manifest (no `package.json`); see `.github/workflows/ci.yml` for the exact command used in CI.
- Playwright `1.65.2` (optional `browser` extra) - used by browser smoke scripts such as `scripts/browser_smoke.py` and `scripts/player_smoke.py`, which drive the `tests/browser/*.html` harnesses.

**Build/Dev:**
- Hatchling `>=1.27` - Python build backend (`pyproject.toml` `[build-system]`); wheel packages `src/avorythm` and includes `src/avorythm/static/**`.
- PyInstaller `6.22.3` (optional `build` extra) - desktop executable, driven by `scripts/build.py` / `scripts/build.ps1`.
- Inno Setup - Windows installer script `installer.iss`.
- Ruff `0.17.6` (lint selects `E, F, I, UP, B, SIM`, line length 100) and mypy `2.4.1` (strict `disallow_untyped_defs`, `packages = ["avorythm"]`) - `pyproject.toml`.
- Pillow `>=10.2,<14` (optional `artwork` extra) - artwork generation scripts `scripts/generate_campaign_art.py`.

## Key Dependencies

**Critical (extension):**
- Gemini Live WebSocket API (Google BidiGenerateContent) - real-time translation and voice, endpoint constant `LIVE_ENDPOINT` in `extension/core.mjs`.
- Gemini REST `generateContent` - translation batches and TTS, endpoints built in `extension/precise-pipeline.mjs` (`#translate`, `#narrateTts`).
- Groq OpenAI-compatible REST - Whisper transcription (`whisper-large-v3`) in `extension/precise-pipeline.mjs` (`#transcribe`) and key check in `extension/background.js` (`verifyGroqAccess`).

**Critical (desktop):**
- `google-genai==3.6.1` - Gemini client (`src/avorythm/gemini.py`).
- `keyring==25.7.0` - OS credential store for API keys (`src/avorythm/config.py`).
- `python-dotenv==1.2.4` - loads `.env` at config time (`src/avorythm/config.py:11,69`). The `.env` file is not present in the repo; only `.env.example` exists.

**Infrastructure:**
- `uvicorn==0.55.0` - ASGI server for the desktop API.
- `numpy==2.4.6` - PCM/audio buffer handling in `src/avorythm/audio.py`.
- `FFmpeg` (GPL-3.0 licensed, bundled notice in `licenses/FFmpeg-GPL-3.0.txt`) - media handling in `src/avorythm/media.py` (ffmpeg usage not re-verified line by line).

## Configuration

**Extension:**
- User settings persisted in `chrome.storage.local` under key `settings`, normalized by `normalizeSettings()` and `DEFAULT_SETTINGS` in `extension/core.mjs`.
- API credentials: see `.planning/codebase/INTEGRATIONS.md` (session storage plus optional local storage).
- Session state: `chrome.storage.session` key `state` (`extension/background.js`).
- Build-time version: `extension/manifest.json` `"version": "1.1.21"` (matches `pyproject.toml` version `1.1.21`).

**Desktop:**
- Environment variables `GEMINI_API_KEY`, `GROQ_API_KEY`, `HTTP_PROXY`, `HTTPS_PROXY` (`src/avorythm/config.py:71,120-121,143-149`).
- `.env` template: `.env.example` (contents not quoted here).

**Build:**
- `pyproject.toml` (Python packaging, tool config), `.editorconfig`, `.gitattributes`, `.signpath/artifact-configuration.xml` (code-signing artifact config), `assets/windows-version.txt`, `installer.iss`.

## Platform Requirements

**Development:**
- Python 3.11 to 3.13; Node 22 for scripts and JS tests.
- Windows, macOS, and Linux are all exercised in CI (`.github/workflows/ci.yml` matrix: `windows-latest`, `macos-latest`, `ubuntu-latest`). Linux CI installs `libportaudio2` via apt.

**Production:**
- Chrome-family browsers >= 116 for the extension, published to the Chrome Web Store (`docs/WEBSTORE_PUBLISHING.md`, `scripts/publish-webstore.mjs`).
- Windows installer (Inno Setup, `installer.iss`) and desktop builds (`.github/workflows/release.yml`) for the Python app.
- GitHub Pages site built from `site/` (`.github/workflows/pages.yml`, `site/build.mjs`).

**Planned product note (for planners):** the target product is a rebranded Chrome-extension-only build. The current extension requires Google Gemini API keys (`extension/core.mjs`) and a Groq key for precise mode; provider sign-in would replace these. No OAuth or subscription-login code exists in the repo (see INTEGRATIONS.md).

---

*Stack analysis: 2026-12-31*
