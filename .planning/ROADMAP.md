# Roadmap

**Modules:** see PROJECT.md.

- [ ] Phase 1: Voice and dubbing test
- [ ] Phase 2: Rebrand and trim to the extension
- [ ] Phase 3: Sign-in and backend
- [ ] Phase 4: jw.org dubbing
- [ ] Phase 5: Titanium UI
- [ ] Phase 6: Publish

## Phase Details

### Phase 1: Voice and dubbing test
**Goal:** Pick the speech-to-text and voice engines from measured results on one jw.org clip.
**Depends on:** nothing
**Requirements:** DUB-03, DUB-05
**Also test:** staying in step with the original video. The current synchronized player records video and replays a copy, and pause or seek on the source does not reset dubbing (extension/background.js).
**Success:** side-by-side samples with voice similarity, delay, cost, handling of several speakers, and a sign-in or credential route the standards permit; the owner picks one.

### Phase 2: Rebrand and trim to the extension
**Goal:** A renamed, extension-only repo with no ties to the original owner.
**Depends on:** nothing
**Requirements:** BRND-01, BRND-02
**Before deleting desktop code:** give the extension its own packaging and release job (today it is packaged inside the Windows desktop job in release.yml and publishing depends on it), and separate tests and i18n checks that read desktop files.
**Success:** owner-reference search finds only attribution and changelog history; checks pass.
**Progress (2026-12-31):** owner links, site, video, marketing art and signing setup removed; product name, new icons and listing pending. Desktop code kept until the voice-helper decision.

### Phase 3: Sign-in and backend
**Goal:** Titanium Licensing sign-in and translation through a rotator lease.
**Depends on:** Phase 2
**Scope:** owner-only Claude access; invitees wait for rotator-held accounts.
**Requirements:** AUTH-01 to AUTH-04, QUAL-03
**Success:** a signed-in user gets a translation; no key or token in the extension.

### Phase 4: jw.org dubbing
**Test content:** morning worship programs first (assumed mostly one speaker), foreign language into the listener's language. Phase 1 tested only English to Spanish, so this direction needs its own speech-to-text, translation and voice check.
**Targets:** stream.jw.org first (signed-in player), then www.jw.org videos.
**First:** reproduce the owner's report (2026-12-31) that the current extension neither buffers nor translates on stream.jw.org. Unconfirmed leads: protected or cross-origin player, media inside a frame the source bridge does not reach, or missing keys or retired model names.
**Goal:** Dubbed, captioned playback in step with the video.
**Depends on:** Phases 1 and 3
**Requirements:** DUB-01 to DUB-07
**Success:** a full jw.org video plays dubbed, surviving pause and seek.

### Phase 5: Titanium UI
**Goal:** Popup, settings and player on the standard.
**Depends on:** Phase 4
**Requirements:** QUAL-01, QUAL-02
**Success:** Titanium UI critique passes. Starts with the shell-map interview.

### Phase 6: Publish
**Goal:** Live in the Chrome Web Store.
**Depends on:** Phase 5
**Requirements:** PUB-01
**Check first:** the sign-in design against the Chrome Web Store AI-restrictions policy (research/PROVIDERS.md).
**Success:** installable from the owner's own listing.
