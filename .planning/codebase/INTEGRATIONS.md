# External Integrations

**Analysis Date:** 2026-12-31

## APIs & External Services

**Google Gemini (primary provider, required):**
- Live translation WebSocket: `wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent` (`LIVE_ENDPOINT` in `extension/core.mjs`).
  - Models: `gemini-3.5-live-translate-preview` (default `LIVE_MODEL`), `gemini-4-live-translate` (`LIVE_MODELS` in `extension/core.mjs`).
  - Setup message built by `setupMessage()` in `extension/core.mjs`: `translationConfig.targetLanguageCode`, `inputAudioTranscription`, `outputAudioTranscription`, `responseModalities: ['AUDIO']`.
  - Client code: `openSocket()` in `extension/offscreen.js` (line ~743); message handling in `handleLiveMessage()` (line ~699).
  - Audio sent as `audio/pcm;rate=16000` via `audioMessage()` in `extension/core.mjs`.
  - Auth: API key in the URL query string (`liveUrl(key)` in `extension/core.mjs`: `?key=${encodeURIComponent(key)}`).
- Live voice-over WebSocket (per-utterance session): `liveVoiceSetupMessage()` in `extension/core.mjs`, used by `#narrateLive` in `extension/precise-pipeline.mjs` (around lines 391-450). Models: `gemini-3.8-live`, `gemini-4-live` (`LIVE_VOICE_MODELS`).
- Translation REST: `POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key=...` in `#translate()` of `extension/precise-pipeline.mjs` (line ~265). Model fallback chain `TRANSLATION_MODELS` (lines 24-35) with local per-model RPM/RPD counters (`#claimModel`) and structured JSON responses.
- Text-to-speech REST: same `:generateContent` endpoint in `#narrateTts()` (line ~371), body from `speechRequest(text, voiceName)` in `extension/core.mjs`. Default model `gemini-3.8-flash-tts` (`VOICE_MODELS[0]`, `DEFAULT_VOICE_MODEL` in `extension/core.mjs`). Also `gemini-3.8-flash-lite-tts`.
- Desktop SDK: `google-genai` client created in `src/avorythm/gemini.py` (lines 180 and 409); gateway class `GeminiGateway` used by `src/avorythm/runtime.py` (line 110).

**Groq (optional, precise/Whisper mode only):**
- Whisper transcription: `POST https://api.groq.com/openai/v1/audio/transcriptions`, multipart form with `model=whisper-large-v3`, `response_format=verbose_json`, `timestamp_granularities[]=segment`, `temperature=0` (`#transcribe()` in `extension/precise-pipeline.mjs`, around lines 524-560). Up to 3 attempts with backoff.
- Key verification: `GET https://api.groq.com/openai/v1/models` with `Authorization: Bearer <key>` (`verifyGroqAccess()` in `extension/background.js`). Maps 401 to `groq_auth_failed`, 403 to `groq_access_forbidden`, 429 to `groq_quota_exceeded`.
- Desktop HTTP client: `GROQ_TRANSCRIPTION_URL = "https://api.groq.com/openai/v1/audio/transcriptions"` in `src/avorythm/groq.py` (line 12).
- Chrome host permission for Groq is optional and requested at runtime: `"optional_host_permissions": ["https://api.groq.com/*"]` in `extension/manifest.json`; requested via `chrome.permissions.request` in `requestGroqPermission()` in `extension/options.js` (line ~186).

**Chrome platform services (not third-party, but external to repo):**
- `chrome.tabCapture.getMediaStreamId` for capturing the selected tab's audio/video (`performStart()` in `extension/background.js`).
- `chrome.downloads` (optional permission) for saving exported recordings to `Downloads/Avorythm` (`extension/player.js` `downloadRecording`, `extension/background.js` message `download`).
- Chrome Web Store publishing: `scripts/publish-webstore.mjs`, `scripts/sync_store_metadata.mjs`, `scripts/translate_store_listings.py`, `docs/WEBSTORE_PUBLISHING.md`.

**Not present (checked):**
- No OpenAI, Anthropic, xAI (Grok), or other LLM SDK or endpoint was found in `extension/` or `src/avorythm/` (grep for `openai`, `anthropic`, `x.ai`, `api.openai` returned no provider calls). Groq is used only for Whisper transcription, not chat.
- No OAuth client, `chrome.identity` usage, `launchWebAuthFlow`, or subscription login exists.

## Data Storage

**Extension storage (all in browser profile):**
- `chrome.storage.local` key `settings`: normalized user settings (`extension/core.mjs` `normalizeSettings`).
- `chrome.storage.local` key `credentials`: `{gemini: {remember, key?}, groq: {remember, key?}}` written only when the user opts in to "remember on this device" (`changeCredential()` in `extension/background.js`). Plain text, not encrypted (stated in `extension/options.js` help text).
- `chrome.storage.session` keys `apiKey`, `groqApiKey` (in-memory for the browser session), `state` (runtime state, `extension/background.js` `setState`/`readState`), `playerSession` (`extension/player.js` `persistPlayerSession`).
- Access level for both local and session storage is set to `TRUSTED_CONTEXTS` at worker start (`extension/background.js` lines 21-26), so content scripts cannot read credentials.
- OPFS (Origin Private File System): synchronized-mode video is written through `CaptureStore` in every synchronized session; dub, captions and timeline are written by `persistSyncArtifacts()` and accessed through `extension/capture-store.mjs` + `extension/capture-store-worker.js` (`FileSystemSyncAccessHandle` in a worker). Only the latest recording is kept, per the `storageNote` string in `extension/player.js`.
- Export output: WebM built in-browser by `extension/recording-export.mjs` (`buildWebAudioRecording`, line 199) and saved through `chrome.downloads`. With recording on, `SessionRecorder` also downloads two WAV and two SRT files at stop.

**Desktop storage:**
- API keys: OS keyring via `keyring` (service names in `KEYRING_SERVICES`, `src/avorythm/config.py` lines ~119-144).
- Settings and recordings directory: `src/avorythm/config.py` `ConfigStore`; recordings path passed to `Runtime` (`src/avorythm/runtime.py` line 21).
- Transcript/job storage: `src/avorythm/transcripts.py`, `src/avorythm/jobs.py` (not read in full for this map).

**File Storage:** Local filesystem only (desktop recordings, extension OPFS and Downloads).

**Caching:** None detected beyond in-memory audio buffers, the translation quota counters in `precise-pipeline.mjs`, and the replay buffer in `offscreen.js` (`capturedVideo`, `syncDubHistory`, `syncCaptionHistory`).

## Authentication & Identity

**Current (API key):**
- Gemini: user pastes an API key in `extension/options.html` (`#apiKey`, input type password). Validation: trimmed, at least 10 characters, printable ASCII only (`changeCredential()` in `extension/background.js`, regex `^[!-~]+$`).
- Groq: separate key (`#groqApiKey`) with the same validation.
- Key distribution inside the extension: `performStart()` in `extension/background.js` reads keys and sends them in the `start` message to the offscreen document: `chrome.runtime.sendMessage({target:'offscreen', type:'start', streamId, config, apiKey, groqApiKey})`.
- Message authorization: credential-mutating messages (`set-key`, `set-groq-key`, `clear-key`, `clear-groq-key`, `set-key-persistence`) are rejected unless `sender.url` starts with the extension origin (`chrome.runtime.onMessage` handler in `extension/background.js`).
- Keys in URLs: Gemini Live and REST calls pass the key as `?key=` in the URL (`liveUrl()` in `extension/core.mjs`; `precise-pipeline.mjs` lines ~265, ~371). Logging or proxy exposure of these URLs is a risk to plan around.
- Desktop: `ConfigStore.get_api_key()` checks env var `GEMINI_API_KEY` / `GROQ_API_KEY`, then keyring, then migrates from older service names (`src/avorythm/config.py` lines 119-133). `set_api_key()` validates with `api_key_problem()` and writes keyring (lines 136-144).

**Planned change (from the owner's timeline):** replace API-key entry with provider sign-in (Claude, ChatGPT, Grok, Gemini subscriptions). Nothing in the repo implements this. Integration points that would change: `readCredentials()`/`changeCredential()` and the `start` message in `extension/background.js`, `liveUrl()` and the `?key=` query in `extension/core.mjs` and `extension/precise-pipeline.mjs`, and the credential UI in `extension/options.html`. Note that the live translation and TTS calls are Gemini-specific (model names, `responseModalities`, `translationConfig`), so other providers would need a separate adapter layer.

## Monitoring & Observability

**Error Tracking:** None. No Sentry, analytics, or telemetry SDK found. `PRIVACY.md` and the options page state "Avorythm has no ads, analytics, or developer-operated server."

**Logs:** Console and in-app status only. Errors are mapped to localized keys in `extension/popup.js` (for example `gemini_socket_failed`) and `extension/player.js` (for example `groqAuthFailed`, `voiceQuotaFailed`).

**Desktop logs:** Not inspected in detail.

## CI/CD & Deployment

**Hosting:**
- Chrome Web Store (extension) - `scripts/publish-webstore.mjs`, `tests/publish-webstore.test.mjs`.
- GitHub Releases (desktop installer and extension zip) - `.github/workflows/release.yml`.
- GitHub Pages (project site from `site/`) - `.github/workflows/pages.yml`.
- Code signing via SignPath - `.signpath/artifact-configuration.xml`, `CODE_SIGNING_POLICY.md`.

**CI Pipeline:**
- GitHub Actions - `.github/workflows/ci.yml` (matrix Windows/macOS/Ubuntu; Python 3.12; Node 22; `pip install -e ".[dev]"`).
- Dependabot - `.github/dependabot.yml`.

## Environment Configuration

**Required env vars (desktop, optional alternative to keyring):**
- `GEMINI_API_KEY` - Gemini key (`src/avorythm/config.py:120`).
- `GROQ_API_KEY` - Groq key (`src/avorythm/config.py:120`).
- `HTTP_PROXY`, `HTTPS_PROXY` - proxy routing (`src/avorythm/config.py:71,146-155`).

**Extension:** no environment variables; configuration is entirely through `chrome.storage` and the options page.

**Secrets location:**
- Extension: `chrome.storage.session` (always) and `chrome.storage.local` (only if "remember" is enabled, unencrypted).
- Desktop: OS keyring, or environment variables loaded from `.env` by `python-dotenv`. No `.env` file is committed (`.gitignore` covers it; only `.env.example` exists).

## Webhooks & Callbacks

**Incoming:** None. The extension has no server. The desktop FastAPI server binds `127.0.0.1:8765` (`src/avorythm/__main__.py:122`) and restricts Host headers to `127.0.0.1` and `localhost` (`src/avorythm/api.py:93`).

**Outgoing:**
- Gemini WebSocket and REST endpoints (see above).
- Groq REST endpoints (see above).
- Chrome Web Store / GitHub release endpoints only from maintainer scripts, not at runtime.

**Extension-internal messaging:**
- `chrome.runtime.sendMessage` between background, offscreen, popup, options, and player (`target: 'offscreen' | 'background'`).
- `BroadcastChannel` between offscreen and the player tab (`extension/player.js` `channel.onmessage` line ~421).
- `chrome.tabs.sendMessage` from background to the captured tab's content script for the subtitle overlay (`broadcastOverlay()` in `extension/background.js`).

---

*Integration audit: 2026-12-31*
