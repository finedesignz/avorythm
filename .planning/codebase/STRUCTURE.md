# Codebase Structure

**Analysis Date:** 2026-12-31

## Directory Layout

```
avorythm/                              # repo root (git, branch main, HEAD 9dcf55f)
├── extension/                         # Chrome MV3 extension (primary; planned rebrand target)
│   ├── manifest.json                  # MV3 manifest, permissions, optional Groq host
│   ├── background.js                  # service worker: lifecycle, credentials, state (531 lines)
│   ├── offscreen.html / offscreen.js  # audio capture + provider I/O engine (976 lines)
│   ├── pcm-worklet.js                 # AudioWorklet: PCM capture (41 lines)
│   ├── precise-pipeline.mjs           # Whisper → Gemini translate → voice pipeline (596 lines)
│   ├── core.mjs                       # shared constants, settings, Live message builders (354 lines)
│   ├── popup.html / popup.js / popup.css          # toolbar popup (252 lines JS)
│   ├── options.html / options.js / options.css    # settings + API key entry (229 lines JS)
│   ├── player.html / player.js / player.css       # synchronized player tab (515 lines JS)
│   ├── recording-export.mjs           # offline WebM export with WebAudio mix (379 lines)
│   ├── capture-store.mjs              # OPFS recording store client (95 lines)
│   ├── capture-store-worker.js        # OPFS sync access handle worker (70 lines)
│   ├── source-bridge.js               # injected into source tab for media state (102 lines)
│   ├── content.js                     # on-page overlay (146 lines)
│   ├── caption-track.js               # caption timeline logic for overlay (154 lines)
│   ├── update-notice.mjs              # update badge logic (78 lines)
│   ├── assets/                        # bundled fonts (vazirmatn-*.woff2) and logo
│   ├── icons/                         # icon16/32/48/128.png, Avorythm.ico
│   └── _locales/<locale>/messages.json  # 51 Chrome locale bundles (en is default)
├── src/avorythm/                      # Python desktop app (secondary)
│   ├── __init__.py, __main__.py       # entry point, uvicorn + pywebview launcher (177 lines)
│   ├── api.py                         # FastAPI routes + Host allow-list (335 lines)
│   ├── runtime.py                     # live session loop (288 lines)
│   ├── gemini.py                      # GeminiGateway over google-genai (651 lines)
│   ├── groq.py                        # Groq Whisper HTTP client (124 lines)
│   ├── audio.py                       # device catalog and capture (303 lines)
│   ├── media.py, recording.py, transcripts.py, jobs.py, quota.py, routing.py, models.py
│   ├── config.py                      # ConfigStore: keyring, env, .env (155 lines)
│   ├── constants.py                   # model names, limits (164 lines)
│   └── static/                        # web UI served by api.py
│       ├── index.html, app.js (827 lines), styles.css
│       ├── help.html/.js/.css, audio-guide.html
│       └── subtitle-window.html/.js/.css
├── tests/                             # ~35 files: test_*.py (pytest) and *.test.mjs (Node)
│   ├── browser/                       # HTML/JS harnesses (driven by scripts/*_smoke.py)
│   └── fake-capture-worker.mjs        # test double for capture worker
├── scripts/                           # build, packaging, store, QA, art generation
│   ├── build.py / build.ps1           # PyInstaller build
│   ├── package-extension.ps1          # extension zip
│   ├── publish-webstore.mjs, sync_store_metadata.mjs, check_store_listings.mjs
│   ├── check_i18n.mjs, export_localization.mjs    # locale QA
│   ├── *_smoke.py                     # browser_smoke.py, player_smoke.py, smoke_gemini.py …
│   ├── generate_*.py, imagegen/, visuals/        # artwork generation inputs
│   └── launcher.py, dev.ps1, install-extension.ps1
├── site/                              # GitHub Pages site (serve.mjs, build.mjs, src/, tools/)
├── store-assets/                      # Chrome Web Store listing assets (8 subfolders)
├── localization/                      # ar, de, en, fr, it, ru JSON (not read by the UI)
├── docs/                              # HELP.*.md, INSTALLATION.*.md, WEBSTORE_PUBLISHING.md, images/
├── assets/                            # branding/ and marketing/ PNGs; windows-version.txt
├── video/                             # promotional video project (not read in detail)
├── licenses/                          # FFmpeg-GPL-3.0.txt, OFL-Vazirmatn.txt
├── .github/                           # workflows (ci, release, pages), issue/PR templates
├── .signpath/                         # SignPath artifact configuration
├── pyproject.toml                     # Python packaging and tool config
├── installer.iss, install-extension.cmd           # Windows installer and helper
├── README*.md, ARCHITECTURE.md, CHANGELOG.md, ROADMAP.md, PRIVACY.md, SECURITY.md, etc.
└── .planning/codebase/                # this analysis (GSD mapping output)
```

Note: `.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/`, and `tests/__pycache__/` and `src/avorythm/__pycache__/` exist as local artifacts (see `.gitignore`).

## Directory Purposes

**`extension/`:**
- Purpose: everything that ships in the Chrome extension package. Flat layout: no subfolders for JS modules.
- Contains: MV3 entry points (background, offscreen, popup, options, player), ES modules (`core.mjs`, `precise-pipeline.mjs`, `recording-export.mjs`, `capture-store.mjs`, `update-notice.mjs`), classic scripts injected into pages (`source-bridge.js`, `content.js`, `caption-track.js`), and static assets.
- Key files: `extension/manifest.json`, `extension/background.js`, `extension/offscreen.js`, `extension/core.mjs`, `extension/precise-pipeline.mjs`.
- Generated: No. Committed: Yes.

**`src/avorythm/`:**
- Purpose: Python package for the desktop app (installed as `avorythm` console script, `pyproject.toml` `[project.scripts]`).
- Contains: server, runtime, provider gateways, audio and media helpers, `static/` UI.
- Key files: `src/avorythm/__main__.py`, `src/avorythm/api.py`, `src/avorythm/runtime.py`, `src/avorythm/gemini.py`, `src/avorythm/config.py`.

**`tests/`:**
- Purpose: pytest and Node tests.
- Naming: Python `test_<module>.py` (for example `tests/test_gemini.py`, `tests/test_groq.py`, `tests/test_config.py`); JavaScript `<feature>.test.mjs` (for example `tests/precise-pipeline.test.mjs`, `tests/credentials.test.mjs`, `tests/synchronized-player-e2e.test.mjs`, `tests/offscreen.test.mjs`, `tests/player.test.mjs`).
- Harness: `tests/browser/*.html` and `*-bootstrap.js` for browser-level checks; `tests/fake-capture-worker.mjs` shared double.

**`scripts/`:**
- Purpose: developer and release tooling. Not shipped in the extension zip.
- Contains: PowerShell and Python build scripts, Node store/publish scripts, smoke tests (`scripts/*_smoke.py`), i18n checks, artwork generators.

**`localization/` and `extension/_locales/`:**
- Purpose: UI strings. `localization/*.json` (ar, de, en, fr, it, ru) is not read by any code found; `scripts/export_localization.mjs` only writes `en.json`, and `scripts/check_i18n.mjs` checks the inline dictionaries, HTML and `extension/_locales` instead. `extension/_locales/` holds Chrome's required `messages.json` per locale; `__MSG_*__` keys are referenced from `extension/manifest.json`.
- Note: many UI strings are also inline in JS (for example the `copy` objects in `extension/player.js` lines ~65-67 and `extension/options.js` lines ~22-49), keyed by locale codes `fa`, `en`, `zh-Hans`.

**`site/`:** Static site generator (`site/build.mjs`, `site/serve.mjs`) with `site/src/*.mjs` pages and image assets.

**`store-assets/`:** Chrome Web Store screenshots and promotional tiles, organized in per-locale or per-purpose subfolders (eight folders at the top level).

**`.planning/`:** GSD planning state. Only `.planning/codebase/` exists (this mapping). Its files are for planners and executors, and are committed by the orchestrator.

## Key File Locations

**Entry Points:**
- `extension/background.js`: service worker (`"service_worker"` in manifest).
- `extension/offscreen.html`: offscreen document shell; loads `extension/offscreen.js`.
- `extension/popup.html`: toolbar popup (`"default_popup"`).
- `extension/options.html`: options page (`"options_ui"`, opens in a tab).
- `extension/player.html`: synchronized player tab created by `performStart()`.
- `src/avorythm/__main__.py`: desktop `main()`.

**Configuration:**
- `extension/manifest.json`: permissions, host permissions, CSP, icons, locale.
- `extension/core.mjs`: `DEFAULT_SETTINGS`, `LIVE_MODELS`, `VOICE_NAMES`, `VOICE_MODELS`, `GROQ_AUDIO_CONSENT_VERSION`.
- `pyproject.toml`: Python dependencies, ruff, mypy, pytest config.
- `.editorconfig`, `.gitattributes`: formatting and EOL.
- `.env.example`: desktop env template (not read for values).

**Core Logic (extension):**
- `extension/background.js`: orchestration and credentials.
- `extension/offscreen.js`: capture, Live socket, dub playback, session recorder.
- `extension/precise-pipeline.mjs`: precise engine.
- `extension/recording-export.mjs`: export.
- `extension/player.js`: synchronized playback.

**Core Logic (desktop):**
- `src/avorythm/runtime.py`, `src/avorythm/gemini.py`, `src/avorythm/groq.py`, `src/avorythm/api.py`.

**Testing:**
- `tests/*.test.mjs` for extension modules; `tests/test_*.py` for desktop; `tests/browser/` for browser harnesses; `scripts/browser_smoke.py`, `scripts/player_smoke.py`, `scripts/smoke_gemini.py` for live checks.

## Naming Conventions

**Files:**
- Extension entry and UI: lowercase, single word per role: `background.js`, `offscreen.js`, `popup.js`, `options.js`, `player.js`, paired with `.html` and `.css` of the same stem.
- Extension modules: kebab-case with `.mjs`: `precise-pipeline.mjs`, `recording-export.mjs`, `capture-store.mjs`, `update-notice.mjs`. Worker: `capture-store-worker.js`.
- Injected page scripts: kebab-case `.js`: `source-bridge.js`, `caption-track.js`, `content.js`.
- Python: snake_case modules (`runtime.py`, `gemini.py`); tests `test_<module>.py`.
- Node tests: `<feature>.test.mjs` with kebab-case feature names, and `tests/fake-capture-worker.mjs` as a helper.

**Directories:**
- `extension/` is flat for code; `extension/assets/`, `extension/icons/`, `extension/_locales/<tag>/` for resources (Chrome locale tags use underscores like `pt_BR`, `zh_CN`).
- Python package in `src/avorythm/`, static UI in `src/avorythm/static/`.

**Identifiers in JS:**
- camelCase for functions and variables (`performStart`, `readCredentials`, `normalizeSettings`), UPPER_SNAKE for constants (`LIVE_MODEL`, `OFFSCREEN_PATH`, `GROQ_AUDIO_CONSENT_VERSION`), `#private` methods on classes (`#translate`, `#narrateTts` in `extension/precise-pipeline.mjs`).
- Message types are kebab-case strings: `'set-groq-key'`, `'source-media-state'`, `'processing-frontier'`, `'dub-chunk'`.

## Where to Add New Code

**New extension feature (UI setting or control):**
- Setting defaults and normalization: `extension/core.mjs` (`DEFAULT_SETTINGS`, `normalizeSettings`).
- Control logic: `extension/background.js` (message branch in the `onMessage` handler).
- UI: `extension/popup.html`/`popup.js` (quick controls) or `extension/options.html`/`options.js` (settings); add strings to the inline `copy` objects (and `extension/_locales/*/messages.json` for manifest keys).
- Tests: `tests/extension.test.mjs` or a new `tests/<feature>.test.mjs`.

**New provider or provider-facing call (relevant to the rebrand):**
- Constants (models, endpoints): `extension/core.mjs`.
- Engine calls: `extension/precise-pipeline.mjs` (REST and Live voice) or `extension/offscreen.js` (Live translate socket).
- Credential custody: `extension/background.js` (`credentialFields`, `readCredentials`, `changeCredential`, `performStart`).
- Credential UI: `extension/options.html` and `extension/options.js`.
- Tests: `tests/credentials.test.mjs`, `tests/precise-pipeline.test.mjs`, `tests/background.test.mjs`.
- Recommended new location for an adapter layer: `extension/providers/` (does not exist yet; would need a `manifest.json` `web_accessible_resources` check only if loaded by content scripts).

**New dubbing voice behavior:**
- Voice lists: `VOICE_NAMES`, `VOICE_MODELS`, `LIVE_VOICE_MODELS` in `extension/core.mjs`.
- Voice request builders: `speechRequest`, `liveVoiceSetupMessage` in `extension/core.mjs`.
- Selection UI: `#syncVoiceName` and `#syncVoiceModel` in `extension/options.html` (lines ~103-104).
- Caveat: no voice-cloning or voice-matching code exists; new logic belongs in the adapter layer above.

**New player or export feature:**
- Playback: `extension/player.js`; export mixing: `extension/recording-export.mjs`; storage: `extension/capture-store.mjs`.

**New desktop feature:**
- Route: `src/avorythm/api.py`; behavior: `src/avorythm/runtime.py` or `src/avorythm/jobs.py`; UI: `src/avorythm/static/app.js`.

**Utilities:**
- Extension shared helpers: `extension/core.mjs` (pure functions, imported by background, offscreen, player, popup, options).
- Desktop helpers: `src/avorythm/constants.py`, `src/avorythm/models.py`.

## Special Directories

**`extension/_locales/`:**
- Purpose: Chrome i18n bundles for store listing and `__MSG_*__` manifest strings.
- Generated: Partly (store metadata comes from `store-assets/LISTING.*.md` via `scripts/sync_store_metadata.mjs`). Separately, `scripts/export_localization.mjs` writes `localization/en.json` from inline UI strings.
- Committed: Yes.

**`store-assets/`:**
- Purpose: store listing images.
- Generated: Partly (`scripts/generate_campaign_art.py`, `scripts/capture_campaign_ui.py`).
- Committed: Yes.

**`.planning/`:**
- Purpose: GSD artifacts.
- Generated: Yes (by GSD commands).
- Committed: Per orchestrator.

**Cache folders (`.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/`, `__pycache__/`):**
- Generated: Yes. Committed: No (ignored via `.gitignore`).

**`video/`:**
- Purpose: promotional video assets and project (contents not read for this map).
- Generated: Likely. Committed: Yes.

## Adding a rebranded extension (planning pointers)

- The rebrand touches `extension/manifest.json` (`name`, `short_name`, `description`, `homepage_url`, `icons`, `action.default_title`), `extension/_locales/*/messages.json`, `localization/*.json`, `extension/assets/` and `extension/icons/`, and `site/` / `store-assets/` for store listings.
- The Python desktop app is independent of the extension package; a "extension-only" product can exclude `src/`, `pyproject.toml` build targets, `installer.iss`, and `scripts/build*.py`.
- Store publishing tools (`scripts/publish-webstore.mjs`, `scripts/sync_store_metadata.mjs`) reference the current listing and would need new IDs and metadata.

---

*Structure analysis: 2026-12-31*
