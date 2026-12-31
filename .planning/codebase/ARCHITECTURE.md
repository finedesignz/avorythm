<!-- refreshed: 2026-12-31 -->
# Architecture

**Analysis Date:** 2026-12-31

## System Overview

Two independent products share one repo and one provider model (Google Gemini, plus optional Groq Whisper):

1. **Chrome extension (primary, the planned product base)** in `extension/`. Captures the selected tab's audio (and video in synchronized mode), streams it to Gemini Live for translation and spoken dubbing, and plays or records the result.
2. **Desktop app (secondary)** in `src/avorythm/`. A FastAPI server on `127.0.0.1:8765` with a static web UI, driving system audio through the Google GenAI SDK.

```text
┌──────────────────────── Chrome browser (MV3 extension) ────────────────────────┐
│                                                                                 │
│  popup.html/popup.js        options.html/options.js     player.html/player.js   │
│  (start/stop, quick view)   (keys, languages, voices)   (synchronized playback, │
│         │                          │                      export via recording-  │
│         │ runtime messages         │                      export.mjs)            │
│         ▼                          ▼                            ▲                │
│  ┌──────────────────────────────────────────────────────────┐   │ BroadcastChannel│
│  │ background.js  (service worker, orchestrator, key store) │───┘                 │
│  │  start/stop lifecycle, state in storage.session,         │                     │
│  │  consent + readiness checks, overlay broadcast           │                     │
│  └──────┬───────────────────────────────┬───────────────────┘                     │
│         │ chrome.offscreen + tabCapture │ chrome.tabs.sendMessage (overlay)       │
│         ▼                               ▼                                         │
│  ┌────────────────────────────┐   ┌────────────────────────────────────────┐     │
│  │ offscreen.js               │   │ content.js + caption-track.js          │     │
│  │ capture, PCM worklet,      │   │ on-page subtitle overlay (Shadow-ish   │     │
│  │ Live socket / precise      │   │ fixed element in the source tab)       │     │
│  │ pipeline, dub playback,    │   └────────────────────────────────────────┘     │
│  │ SessionRecorder (OPFS)     │                                                  │
│  └──────┬─────────────────────┘                                                  │
│         │ WebSocket / fetch with API key                                         │
└─────────┼────────────────────────────────────────────────────────────────────────┘
          ▼
   Google Gemini Live (BidiGenerateContent)  ·  Gemini generateContent (translate, TTS)
   Groq OpenAI-compatible Whisper (precise mode only)

┌──────────────────────── Desktop (Python) ───────────────────────────────────────┐
│ __main__.py (pywebview window + uvicorn 127.0.0.1:8765)                         │
│   └─ api.py (FastAPI routes, Host allow-list) → runtime.py (session loop)       │
│        ├─ audio.py (device capture) → gemini.py (GeminiGateway, google-genai)   │
│        ├─ groq.py (Whisper HTTP)                                                 │
│        ├─ jobs.py / media.py / transcripts.py / recording.py (files, ffmpeg)     │
│        └─ config.py (ConfigStore: keyring + env + .env)                          │
│   static/ (index.html, app.js, help, subtitle-window) served by api.py           │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## Component Responsibilities

| Component | Responsibility | File |
|-----------|----------------|------|
| Service worker | Orchestrates start/stop, owns credentials, serializes state writes, decides what to inject, handles update messages | `extension/background.js` |
| Shared core | Constants (models, endpoints, voices), settings normalization, Live setup/audio message builders, transcript merging, SRT, WAV header, PCM extraction | `extension/core.mjs` |
| Offscreen engine | Tab stream capture, AudioWorklet PCM, Gemini Live socket, sync-mode MediaRecorder bridge, dub playback, session recording | `extension/offscreen.js` |
| Precise pipeline | Groq Whisper chunks → Gemini batch translation → per-segment narration (TTS or Live voice) → timed dub cues | `extension/precise-pipeline.mjs` |
| Player | Synchronized player tab: MediaSource buffer, dub scheduling via WebAudio, captions, export trigger | `extension/player.js` |
| Export | Offline WebM assembly: plays recorded video + dub with WebAudio ducking and MediaRecorder | `extension/recording-export.mjs` |
| Capture store | Persists the latest recording in OPFS through a dedicated worker with sync access handles | `extension/capture-store.mjs`, `extension/capture-store-worker.js` |
| Source bridge | Injected into the source tab to read `<video>/<audio>` time, duration, ended state and report to background | `extension/source-bridge.js` |
| Overlay | On-page captions with sentence/scroll modes and reading-time holds | `extension/content.js`, `extension/caption-track.js` |
| Update notice | Detects Chrome-downloaded updates and surfaces a badge; applies via `chrome.runtime.reload()` only when idle | `extension/update-notice.mjs` |
| Popup / options | UI: start/stop, output mix, language; options holds API keys, consent, voice and engine choice | `extension/popup.js`, `extension/options.js` |
| Desktop runtime | Live session loop (capture → send → receive → mix) | `src/avorythm/runtime.py` |
| Desktop gateway | Gemini SDK wrapper | `src/avorythm/gemini.py` |
| Desktop server | Routes, loopback/host checks, static UI | `src/avorythm/api.py`, `src/avorythm/__main__.py` |

## Pattern Overview

**Overall:** Message-passing, service-worker orchestration over an offscreen audio engine. No framework; plain ES modules and classic scripts. The extension follows an event-driven pattern with a single serialized state store in `chrome.storage.session`.

**Key Characteristics:**
- All mutable runtime state lives in `chrome.storage.session` under key `state`, read and written through `readState()`/`setState()` in `extension/background.js`. Writes are serialized with a promise queue (`serialize()`, `stateQueue`).
- Lifecycle operations (`start`, `stop`, `clearCredential`) are serialized in `lifecycleQueue` (`runLifecycle()`); credential writes in `credentialQueue` (`runCredentials()`).
- The offscreen document is the only context that performs media capture and provider network I/O during a session. It is created on demand with `chrome.offscreen.createDocument` (`ensureOffscreenDocument()`, `extension/background.js`).
- Settings are a single normalized object (`normalizeSettings()` in `extension/core.mjs`); every entry point normalizes incoming config before use.
- Two dubbing engines selected by `settings.syncCaptionEngine`: `'gemini'` or Live model names → Live socket path; `'whisper'` → `PreciseDubbingPipeline` (only in synchronized mode).

## Layers

**Control layer (service worker):**
- Purpose: consent gating, credential custody, lifecycle, state, overlay broadcast, update gating.
- Location: `extension/background.js`
- Contains: `performStart`, `performStop`, `changeCredential`, `readCredentials`, `verifyGroqAccess`, message router.
- Depends on: `extension/core.mjs`, `extension/update-notice.mjs`, Chrome APIs.
- Used by: popup, options, player, content scripts (via messages), offscreen (via `source-media-state`, `bridge-state`).

**Engine layer (offscreen document):**
- Purpose: real-time audio and provider I/O.
- Location: `extension/offscreen.js`, `extension/pcm-worklet.js`, `extension/precise-pipeline.mjs`, `extension/recording-export.mjs` (export is invoked from the player).
- Contains: `begin()`, `end()`, `openSocket()`, `handleLiveMessage()`, `playDubbed()`, `SessionRecorder`, `PcmWriter`, `CapturedVideo`, `PreciseDubbingPipeline`.
- Depends on: `extension/core.mjs`, `extension/precise-pipeline.mjs`, Web APIs (WebSocket, AudioContext, MediaRecorder, OPFS).
- Used by: background via `chrome.runtime.sendMessage({target: 'offscreen', ...})`.

**Presentation layer (extension pages and overlay):**
- Purpose: user controls, playback, captions.
- Location: `extension/popup.*`, `extension/options.*`, `extension/player.*`, `extension/content.js`, `extension/caption-track.js`.
- Depends on: background (messages), `extension/core.mjs`.

**Shared domain layer:**
- Purpose: constants, pure functions, testable logic.
- Location: `extension/core.mjs` (imported by everything above); `extension/caption-track.js` mirrors `captionSegments()` because classic scripts cannot import modules (comment at top of that file).

**Desktop layers:**
- Transport/API: `src/avorythm/api.py`, `src/avorythm/__main__.py`
- Session/orchestration: `src/avorythm/runtime.py`, `src/avorythm/jobs.py`
- Providers: `src/avorythm/gemini.py`, `src/avorythm/groq.py`, `src/avorythm/quota.py`
- Audio/media: `src/avorythm/audio.py`, `src/avorythm/media.py`, `src/avorythm/recording.py`
- Config and constants: `src/avorythm/config.py`, `src/avorythm/constants.py`, `src/avorythm/models.py`

## Data Flow

### Primary Request Path: Live translate (low-latency or synchronized with Gemini engine)

1. User presses Start in `extension/popup.js` → `send({type:'start', config})` to background.
2. `performStart()` in `extension/background.js` checks: `consentVersion === 1`, downloads permission if recording, Gemini key present in session storage or local storage, Groq readiness when `usesGroqAudio()` (`extension/core.mjs`).
3. Background calls `ensureOffscreenDocument()`, `chrome.tabCapture.getMediaStreamId({targetTabId})`, and in synchronized mode injects `extension/source-bridge.js`, pauses the source media (`controlSourceMedia`), creates the player tab.
4. Background sends `{target:'offscreen', type:'start', streamId, config, apiKey, groqApiKey}` (`extension/background.js`, `performStart`).
5. Offscreen `begin()` (`extension/offscreen.js`) first calls `openSocket()` (Live path, sends `setupMessage()` from `extension/core.mjs`) or builds the precise pipeline.
6. It then opens tab audio with `openTabStream()`, creates the `AudioContext`, loads `pcm-worklet.js` and connects the capture node. Chunks queue in `audioBacklog` until `setupComplete`.
7. Server messages go to `handleLiveMessage()` (`extension/offscreen.js` line ~699): `inputTranscription`/`outputTranscription` → `mergeTranscript()` (core) → `report()` to background via `bridge-state` → overlay; `modelTurn.parts[].inlineData` → `playDubbed()` (line ~623).
8. Background stores the text (`bridge-state` handler) and calls `broadcastOverlay()` → `chrome.tabs.sendMessage` to the content script.

### Precise (Whisper) path

1. `begin()` builds `PreciseDubbingPipeline` (`extension/offscreen.js` line ~845) with `geminiKey`, `groqKey`, `targetLanguage`, `voiceName`, `voiceModel`.
2. Audio is cut into 12-second windows with 1.5-second overlap (`WINDOW_BYTES`, `OVERLAP_BYTES` in `extension/precise-pipeline.mjs` lines 17-18), sent to Groq (`#transcribe`).
3. Segments are batch-translated by Gemini `generateContent` (`#translate`) using a model fallback list with local quotas (`TRANSLATION_MODELS`).
4. Each translated segment is voiced (`#narrate` → `#narrateTts` or `#narrateLive`), fitted to its time slot with `fitNarrationDuration()` (exported, line ~68), and emitted with `onDub({data, start, duration})`. Captions are emitted with `#publishCaption`.
5. Offscreen posts `dub-chunk` and `caption` messages over the sync bridge; `extension/player.js` schedules the PCM with WebAudio at its timeline offset (`scheduleDub()`, line ~216) and shows captions (`updateCaptions()`, line ~243).

### Synchronized replay, recording and export

1. `startMediaBridge()` in `extension/offscreen.js` records the captured tab with `MediaRecorder` in every synchronized session, whatever the `recording` setting. Chunks go to `CapturedVideo`, then `CaptureStore` (`extension/capture-store.mjs` and its worker), in OPFS. The replay buffer is `capturedVideo`, `syncDubHistory` and `syncCaptionHistory`.
2. The player (`extension/player.js`) plays that copy through `MediaSource` while capture continues. At stop, `persistSyncArtifacts()` also writes a dubbed WAV, both SRTs and a timeline JSON to OPFS. They stay until the next synchronized session.
- `SessionRecorder` is separate: it runs only when `config.recording` is on (either mode) and at stop downloads `original.wav`, `source.srt`, `dubbed.wav` and `translated.srt` to `Downloads/Avorythm/<stamp>/`.
3. On "Build & download": `buildWebAudioRecording()` in `extension/recording-export.mjs` (line ~199) re-plays the video, mixes original audio (ducked when dub speaks) and dub PCM, and records a WebM; `downloadRecording()` (`extension/player.js` line ~377) calls `chrome.downloads` through background message `download`.

**State Management:**
- Background: `chrome.storage.session.state` (serialized writes, `setState`).
- Offscreen: module-level `let` variables (`stream`, `socket`, `config`, `precisePipeline`, `syncInit`, `syncFinal`, ...) in `extension/offscreen.js`. This state is lost if the offscreen document is closed; background recreates it on the next start.
- Player: module-level state plus `chrome.storage.session.playerSession` for restore (`persistPlayerSession`, `extension/player.js` line ~364).

## Key Abstractions

**Normalized settings (`normalizeSettings`):**
- Purpose: one schema for all contexts, with migration from legacy `audioMode` fields.
- Examples: `extension/core.mjs` (`DEFAULT_SETTINGS`, `DEFAULT_OUTPUT_MIX`, `normalizeOutputMix`, `legacyOutputMix`).
- Pattern: pure function; clamps numbers (`clampOffset` ±10 s, `syncBufferSeconds` 8–60, `subtitleLines` 1–6).

**Credential record (per provider):**
- Purpose: keeps "remember on device" separate from session key.
- Examples: `credentialFields = {gemini: 'apiKey', groq: 'groqApiKey'}` in `extension/background.js` (line 35); `readCredentials()` and `changeCredential()`.
- Pattern: session storage is authoritative for the browser session; local storage holds `{remember, key}` only if opted in.

**Live message contract:**
- Purpose: keep Gemini Live framing in one place.
- Examples: `setupMessage`, `liveVoiceSetupMessage`, `audioMessage`, `speechRequest` (`extension/core.mjs`).

**Transcript tracker:**
- Purpose: turn streaming partial transcripts into committed sentences with start/end times.
- Examples: `mergeTranscript(tracker, text, finished, now)` in `extension/core.mjs`; `trackSpeech`, `claimSpeechInterval` in `extension/offscreen.js` (lines ~296-345).
- Pattern: sentence-ending punctuation (`SENTENCE_ENDINGS`) or turn finish commits a segment.

**PreciseDubbingPipeline:**
- Purpose: Whisper-timed, translated, voiced segments with quotas and fallbacks.
- Examples: `extension/precise-pipeline.mjs` class (line ~136); `#claimModel` quota (line ~241).
- Pattern: model fallback chain; `unavailableModels` set on HTTP 404; errors carry `status`.

## Entry Points

**Extension service worker:**
- Location: `extension/background.js` (`chrome.runtime.onMessage.addListener` at line 438; `chrome.runtime.onInstalled` at line 415; `chrome.tabs.onRemoved` at line 526)
- Triggers: install/update, any extension message, tab removal (`chrome.tabs.onRemoved`, stops the session if the capture or player tab closes).
- Responsibilities: lifecycle, credentials, state, overlay.

**Offscreen document:**
- Location: `extension/offscreen.html` → `extension/offscreen.js` (listener near line ~963)
- Triggers: background `start`, `stop`, `audio` (live config change) messages.

**Popup:** `extension/popup.html` → `extension/popup.js`. **Options:** `extension/options.html` → `extension/options.js` (opened via `chrome.runtime.openOptionsPage`). **Player:** `extension/player.html` → `extension/player.js`, opened by background in synchronized mode.

**Content scripts:** `extension/source-bridge.js` (injected on demand, `executeScript`), `extension/content.js` + `extension/caption-track.js` (injected on demand for overlays, `injectOverlay()`). Neither is declared in `manifest.json` `content_scripts`; both are injected programmatically, which relies on the `scripting` and `activeTab` permissions.

**Desktop:** `src/avorythm/__main__.py:main()` (line ~98) → uvicorn on `127.0.0.1:8765`, pywebview window; `src/avorythm/api.py` routes.

## Architectural Constraints

- **Threading:** Extension: single-threaded JS event loop per context; heavy work (OPFS writes) in `extension/capture-store-worker.js`; audio processing in an AudioWorklet (`extension/pcm-worklet.js`). Desktop: asyncio (`runtime.py` `_send`, `_receive`, `_capture` tasks).
- **Global state:** `extension/background.js` module-level queues and `defaultState`; `extension/offscreen.js` module-level session variables (lines ~60-110); `extension/player.js` module-level playback state.
- **Circular imports:** None detected in `extension/` (modules form a DAG rooted at `core.mjs`).
- **Single live session:** Only one capture session at a time. `begin()` throws `capture_already_active` if `stream` is set (`extension/offscreen.js` ~line 815); `performStart()` returns early when `active`.
- **Provider lock-in:** Gemini-specific model names, `responseModalities`, `translationConfig`, and prebuilt voice names are hard-coded in `extension/core.mjs` and `extension/precise-pipeline.mjs`. Any non-Gemini provider requires a new adapter; no abstraction exists yet.
- **API key transport:** keys travel in URL query strings for Gemini (`liveUrl`, `generateContent?key=`) and in runtime messages between extension contexts. Keys are never sent to a developer server.
- **Consent gate:** `consentVersion` must equal 1 before start (`performStart`); Groq audio has a separate `GROQ_AUDIO_CONSENT_VERSION` (`extension/core.mjs`).
- **Update gate:** `updateBlocker()` in `extension/background.js` blocks applying an update during an active session or while a player tab is open.

## Anti-Patterns

### Hard-coded provider endpoints in pipeline code

**What happens:** Model IDs and URLs are inline in `extension/precise-pipeline.mjs` (`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=...`) and in `extension/core.mjs` (`LIVE_ENDPOINT`).
**Why it's wrong here:** Switching providers or moving to subscription sign-in means editing the engine in several places; quota logic and voice names are also Gemini-specific.
**Do this instead:** Put provider calls behind one adapter module (for example a new `extension/providers/` folder) that exposes transcribe, translate, speak, and live-stream methods. Start from the seams already present: `#translate`, `#narrateTts`, `#narrateLive`, `#transcribe`, `openSocket`.

### Keys passed in URL query strings

**What happens:** `liveUrl(key)` and the REST `?key=` parameter in `extension/precise-pipeline.mjs`.
**Why it's wrong here:** URLs can appear in network logs and proxy traces; the same key is also copied into every engine message.
**Do this instead:** For Gemini REST, use the `x-goog-api-key` header; for Live, check whether the current API supports header or ephemeral-token auth before changing it. Keep the key inside the offscreen document only.

### Unencrypted "remember" storage

**What happens:** `chrome.storage.local.credentials` holds raw keys when "remember on this device" is on (`changeCredential()`, `extension/background.js`).
**Why it's wrong here:** Any extension context with local-storage access can read it; the options text itself warns it is not encrypted.
**Do this instead:** Prefer session-only keys, or replace with OAuth tokens held by the background and refreshed on demand.

## Error Handling

**Strategy:** Typed error codes (strings) thrown in background and offscreen, mapped to localized messages in the UI (`popup.js` `errors` table, `player.js` `preciseWarningKey()` at line ~77).

**Patterns:**
- Background catches start failures in `cleanupFailedStart()` and always resets `active:false`, closes the offscreen document, and removes the player tab (`extension/background.js`).
- Offscreen `begin()` failure calls `end(false)` and reports `{active:false, status:'error', error}` (`extension/offscreen.js` handler ~line 967).
- Precise pipeline retries Groq up to 3 times and Gemini via model fallback; timeouts use `*_timeout` codes (`extension/precise-pipeline.mjs`).
- Warnings (non-fatal) go through `onWarning` and leave the original recording in place (`player.js` `preciseWarningKey`).

## Cross-Cutting Concerns

**Logging:** `console` only in extension code; no structured logger.
**Validation:** `normalizeSettings()` for config; `changeCredential()` for key format (`^[!-~]+$`, length ≥ 10); `clampOffset()` for sync offsets; `shiftSrt()` in `extension/core.mjs` for subtitle timing.
**Authentication:** Provider API keys only (see INTEGRATIONS.md). Extension-page credential messages are gated by `sender.url` (`extension/background.js` onMessage). Storage access is restricted to `TRUSTED_CONTEXTS` (`extension/background.js` lines 21-26).
**Consent:** Explicit consent versions in settings (`consentVersion`, `groqAudioConsentVersion`) and checked both in options UI and in `performStart()`.

---

*Architecture analysis: 2026-12-31*
