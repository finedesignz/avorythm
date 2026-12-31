# Phase 1 results (partial): voice and dubbing test, 2026-12-31

## Setup
- One 127 s jw.org ministry video, English to Spanish, downloaded for a private test; no video, audio or lines in the repo.
- 4 CPU cores, no GPU. Cost $0: no API keys, nothing sent to any voice service.
- faster-whisper small.en; speaker clustering on Resemblyzer embeddings; translation by Claude.
- Voices: Chatterbox multilingual (cloning), Kokoro-82M (preset).
- 19 transcribed fragments, merged into 11 lines after hand-fixing 3 wrong speaker labels.

## Measured (main speaker)
| | Chatterbox (cloned) | Kokoro (preset) |
|---|---|---|
| Similarity to the speaker | 0.85 | 0.60 |
| Synthesis time / speech length | 4.9x | 0.2x |
| First line synthesis, model loaded | 20.5 s | 0.8 s |
| Words matched when re-transcribed (of 99; extra words not penalized) | 93 | 95 |

Speech to text: 9.4 s. Similarity baselines (English to English, long samples): same person 0.92, other voice 0.74. Coarse; judge by ear.

## Findings
- Cloning scored much higher than preset voices for the main speaker.
- Other speakers: not assessed. Only 3.3 s of unverified fragments, too little to judge or to clone.
- Cloned lines often run longer than the original (up to about 1.6x), which affects staying in step (DUB-02).
- This cloning setup on this CPU is slower than playback. Faster hardware, settings and engines were not tested.
- Preparing the dub ahead needs the audio before it plays, which the current design (work only from the playing tab, keep nothing) does not allow. Open.
- These Python engines cannot run inside an extension: they need a helper app on the viewer's computer or a server. Whether sending the audio to a server is allowed under the site's terms is unresolved (PROJECT.md).

## Phase 1 items still open
Speed on the owner's computer; multiple speakers; other speech-to-text engines; hosted voice engines and their sign-in route and cost; live tab capture, pause and seek. XTTS-v2 was not run (its non-commercial license needs the owner's acceptance).

## Recommendation
Keep cloning as the target and measure its speed on the owner's computer before settling the design. If it keeps up, run it in a local helper app (the existing desktop Python app can be its base).

## Target laptop (2026-12-31)

Core Ultra 7 155H, 31.5 GB RAM, Intel Arc integrated graphics, no NVIDIA GPU. Chatterbox
multilingual, 11 Spanish lines. "x" = synthesis time / speech length.

| Run | x | First line |
|---|---|---|
| Intel Arc | 4.1x | 26.6 s |
| CPU, 16 threads | 4.9x | 25.9 s |
| CPU, 6 threads | 6.1x | 31.4 s |

Result: live cloned dubbing is not possible on this laptop with this engine (needs at least 4x faster).
Voice likeness was not judged by ear. Kokoro presets were not run on the laptop.
