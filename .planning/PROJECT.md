# Project: jw.org dubbing extension (working title; fork of Avorythm)

## What this is
A rebranded Chrome extension, built from the Avorythm fork, that translates and dubs video on stream.jw.org (main target; signed-in viewers) and www.jw.org (secondary).

## Main use
Listening to foreign-language programs on stream.jw.org: mainly morning worship, also spiritual gems and Bethel lectures. Direction: foreign speech into the listener's language (assumed English; not confirmed).

## Core value
Watch a jw.org video in your language, dubbed in a voice as close to the speaker's as possible.

## Owner directions (Dec 31, 2026)
- Make the fork an own product; do not track upstream.
- Subscription login (Claude, Codex, Grok, Gemini) instead of API keys.
- Rebrand and republish as a Chrome extension.
- Designed for jw.org streaming video; match the speaker's voice if possible.
- Follow the MCP Factory development and Titanium UI standards, including the token rotator sign-in directions.

## Modules
- Planned, none installed yet (install skills in MCP Factory): Titanium Licensing (dev:install-titanium-licensing), Claude token rotator (dev:install-llm-oauth), Zero Exposure (security:install-zeroexposure), observability (dev:install-observability), Titanium UI (design-ui:titanium-ui).
- New: jw.org dubbing extension, a small backend (FastAPI, PostgreSQL) that holds leases and runs translation.
- Runs on its own: the backend service.

## Constraints
- jw.org Terms of Use (https://www.jw.org/en/terms-of-use/) ban software specifically made to collect, download or extract data or text from the site, and bundling its media or artwork in an app. Whether live capture and dubbing of a playing video is allowed is not stated: unresolved. Design choice meanwhile: work only from the playing tab, keep no copy of the video, save or export nothing (transcript text goes to our backend for translation and audio to the chosen speech engine), no subtitle or file scraping, no JW names or artwork.
- Anthropic does not permit third-party developers to route other users' requests through subscription plan credentials (https://code.claude.com/docs/en/legal-and-compliance). No invitee exception is stated, so the rotator plan carries account risk for anyone but the owner.
- No LLM API keys (standard rule 22c).
- MIT license: keep the original copyright notice.

## Audience
The owner and invited people; unlisted store listing (owner choice, 2026-12-31). Claude access starts with the owner only; invitees are added once the token rotator can hold their own accounts (planned, not built).

## Key decisions
| Date | Decision | Why |
|---|---|---|
| 2026-12-31 | Own product, not an upstream contribution | Owner choice |
| 2026-12-31 | Claude access through the token rotator | Owner direction |
| 2026-12-31 | Install the rotator although dev:install-llm-oauth stops on forks | The owner made this fork their own product and directed rotator use; needs a recorded deviation in Phase 3 |

## Open decisions
1. Voice engine: no verified subscription sign-in covers live speech translation or voice cloning. Settle after the Phase 1 test.
2. AI assistant: the standard requires it in every app with AI embedded. Decide whether a dubbing extension is exempt.
