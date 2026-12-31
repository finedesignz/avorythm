# Requirements (v1)

**Modules:** installs Titanium Licensing, token rotator access, Zero Exposure, observability, Titanium UI; new extension and backend.

## Voice and dubbing
- [ ] DUB-01 Dub the audio of a playing video on stream.jw.org (first) or www.jw.org into a chosen language.
- [ ] DUB-02 Dub stays in step with the picture, including pause and seek.
- [ ] DUB-03 Output voice is matched to the speaker as closely as the chosen engine allows; falls back to a chosen preset voice and says so.
- [ ] DUB-04 Translated captions on screen.
- [ ] DUB-05 More than one speaker gets distinct voices.
- [ ] DUB-06 No saved or exported copy of jw.org video or audio; the fork's record, export and download features are removed, and the buffered replay player keeps nothing on disk (it writes video to browser storage today).
- [ ] DUB-07 A written data flow: what leaves the device, where it goes, how long it is kept.

## Sign-in and model access
- [ ] AUTH-01 Sign in through Titanium Licensing; no API key or token fields.
- [ ] AUTH-02 Translation runs on the backend with a rotator lease; no token reaches the extension.
- [ ] AUTH-03 Codex and Grok connections, only where the provider's terms and the standard allow.
- [ ] AUTH-04 Gemini sign-in: blocked on provider terms (research/PROVIDERS.md).

## Brand and publish
- [ ] BRND-01 New name, logo and icons with no JW names or artwork.
- [ ] BRND-02 No remaining links, IDs or publish settings of the original owner (codebase/CONCERNS.md); MIT notice kept.
- [ ] PUB-01 Own Chrome Web Store item, privacy policy and listing.

## Quality
- [ ] QUAL-01 Screens follow Titanium UI and pass its critique.
- [ ] QUAL-02 Existing checks stay green for kept code.
- [ ] QUAL-03 Error capture (Zero Exposure) and structured logs (observability standard) in the backend and extension.

## Out of scope for v1
- Desktop app and uploaded-media studio (removed in Phase 2).
- Sites other than stream.jw.org and www.jw.org.
- Downloading or redistributing jw.org media.

## Traceability
| Requirement | Phase |
|---|---|
| DUB-03, DUB-05 (engine choice) | 1 |
| BRND-01, BRND-02 | 2 |
| AUTH-01 to AUTH-04, QUAL-03 | 3 |
| DUB-01 to DUB-07 | 4 |
| QUAL-01, QUAL-02 | 5 |
| PUB-01 | 6 |
