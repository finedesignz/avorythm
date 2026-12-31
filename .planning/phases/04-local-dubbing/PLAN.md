# Phase 4, first slice: live dubbing with a ready-made voice (2026-12-31)

Owner choice: ready-made voice, live. Built ahead of Phase 3, because translating into English
runs locally (Whisper) and needs no sign-in.

- Helper `src/avorythm/local_dub.py`: localhost WebSocket in the Gemini Live message shape;
  faster-whisper `translate`, Kokoro voice; extension origins only; nothing saved.
- Extension: `engine: 'local'` by default; on-page mode, English only.
- Data flow (DUB-07): tab audio goes to 127.0.0.1 and is discarded after the dub plays.
- Not done: pause and seek sync, captions checked on stream.jw.org, speaker distinction, voice
  cloning, removal of the Gemini paths and key screens, sign-in (Phase 3), Titanium UI (Phase 5).
