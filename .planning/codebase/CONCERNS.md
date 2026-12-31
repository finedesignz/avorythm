# Codebase Concerns

**Analysis Date:** 2026-12-31

## Inherited Owner References (rebrand and republish risk)

This fork is a copy of `msmahdinejad/avorythm`. Everything below points at the original owner, Mohammad Saleh Mahdinejad (`msmahdinejad`), and will keep pointing there until it is changed. The `origin` remote of this clone is `https://github.com/finedesignz/avorythm.git` (`git remote -v`), so the fork owner and the original owner differ.

### Chrome Web Store listing ID `kbdbbedijheicmmnmoidamdaodjbhjje`

- The ID is a hard-coded store URL and identifies the original published listing. It appears in:
  - `site/src/languages.mjs:44` (`STORE_URL`, used by every "Add to Chrome" button in `site/src/page.mjs:64, 193, 363, 441`)
  - `README.md:39, 92` and the same link in `README.ar.md:23, 59`, `README.de.md:22, 40`, `README.fa.md:40`, `README.fr.md:24, 38`, `README.it.md:23, 40`, `README.ru.md:50`, `README.zh-CN.md:15`
  - `docs/HELP.md:76`, `docs/HELP.ar.md:22`, `docs/HELP.fa.md:78`, `docs/HELP.it.md:22`, `docs/HELP.ru.md:22`, `docs/HELP.zh-CN.md:3, 40`
  - `video/films/tutorial/page/scenes.js:78` (`/detail/avorythm/kbdbb…`), `video/films/tutorial/page/scenes2.js:138` and `scenes3.js:159` (`chrome-extension://kbdbb…`), `video/films/demo/film.js:192`, `video/films/PRODUCTION.md:35`
- `extension/manifest.json` has no `key` field, so the extension ID is assigned by the store to the listing that uploads the package. A new listing gets a new ID. Existing users of the original listing will not receive a fork's updates.
- The store listing is not created by this repo (`docs/WEBSTORE_PUBLISHING.md:5`: "What it cannot: create the item"), so a fork needs its own item and its own ID in every link above.

### Chrome Web Store publish workflow

- `.github/workflows/release.yml:248-256`: the `webstore` job runs only when the repository variable `CWS_AUTO_PUBLISH` is `'true'`, in the `chrome-web-store` environment. In a fork, enabling it would publish under the fork owner's secrets. Leave it unset until the fork has its own item and secrets.
- `scripts/publish-webstore.mjs:52-60` reads `CWS_CLIENT_ID`, `CWS_CLIENT_SECRET`, `CWS_REFRESH_TOKEN`, `CWS_PUBLISHER_ID`, `CWS_EXTENSION_ID` from the environment. No owner ID is hard-coded there. The owner-specific values are the secrets and variables, which a fork does not inherit.
- `docs/WEBSTORE_PUBLISHING.md:14, 15, 37` describe the one-time setup against the account that owns the extension.

### Chrome update checks and links

- `extension/update-notice.mjs:5`: `CHANGELOG_URL` points at `msmahdinejad/avorythm/.../CHANGELOG.md`. This is shown in the "What's new" flow.
- `extension/update-notice.mjs:63-71`: `check()` calls `chromeApi.runtime.requestUpdateCheck()`. This is Chrome's own update channel, so update delivery depends on the store listing ID above, not on a URL in the repo. The file header (lines 1-5) states the module makes no network request of its own.
- `extension/popup.html:37` (What's new link), `extension/popup.html:83` (help and project links), `extension/popup.js:70` (help link), `extension/options.html:112` (privacy, help and project links), `extension/options.js:60` (help link), `extension/manifest.json:16` (`homepage_url`).
- `tests/extension.test.mjs:113` hard-codes `const homepage = 'https://github.com/msmahdinejad/avorythm'` and asserts it equals `manifest.homepage_url`, and that `src/avorythm/static/index.html` and `extension/popup.html` contain it. Changing the homepage fails this test until the test is also updated.

### Desktop app and site links

- `src/avorythm/static/index.html:228` and `src/avorythm/static/help.html:40`: footer links to `https://github.com/msmahdinejad/avorythm`.
- `pyproject.toml:12` (`authors` = Mohammad Saleh Mahdinejad), `pyproject.toml:47-49` (`Homepage`, `Documentation`, `Issues` URLs).
- `installer.iss:4` (`MyAppPublisher`), `installer.iss:5` (`MyAppURL`), `installer.iss:11-14` (`AppPublisher`, `AppPublisherURL`, `AppSupportURL`, `AppUpdatesURL` pointing at the original repo's `releases`), `installer.iss:30-31` (`VersionInfoCompany`, copyright line with the original author's name).
- `installer.iss:8`: `AppId={{AFCD98B9-7323-4FE9-BCCF-C105D2148BB1}`. This GUID identifies the installed product in Windows. A fork that ships under a different name but keeps this GUID will be treated as an upgrade of the original installation. A fork should generate a new GUID.
- `scripts/build.py:13`: `MACOS_BUNDLE_IDENTIFIER = "io.github.msmahdinejad.avorythm"`. This identifies the macOS app bundle and is used for codesigning at `scripts/build.py:92-93` and `:206-207`.
- `LICENSE:3`: `Copyright (c) 2026 Mohammad Saleh Mahdinejad`. Keep the MIT notice; replace the name only where the fork's own copyright is claimed.
- `site/src/page.mjs:67` (JSON-LD `author`), `:522` (`gh-repo` mock showing `msmahdinejad / avorythm`), `:556` (footer credit), `:18` (`RELEASE` base URL), `:435` (download URLs built from it).
- `site/tools/make-og.mjs:73`: social image text `msmahdinejad.github.io/avorythm`.
- `store-assets/LISTING.en.md:34, 36, 38` and every other `store-assets/LISTING.*.md`: source, guide and privacy URLs. `scripts/translate_store_listings.py:149-151` writes the same three owner URLs into generated listing files.
- `.github/ISSUE_TEMPLATE/config.yml:4` (security advisories link) and `:7` (installation guide link). `PRIVACY.md:26, 49` (GitHub Issues link for privacy requests). `ROADMAP.md:24`. `README.md:15, 23-25, 38-39, 82, 92`. `docs/HELP.md:3, 22`.
- `extension/options.js` and `extension/popup.js` build the help link from the same owner repo at `options.js:60` and `popup.js:70`.

### Pages and site data

- `site/src/languages.mjs:42` (`REPO = 'msmahdinejad/avorythm'`), `:43` (`REPO_URL`), `:45` (`SITE_URL` defaults to `https://msmahdinejad.github.io/avorythm/`; override with the `SITE_URL` environment variable).
- `site/src/js/40-github.js:4` and `:39`: the browser calls `https://api.github.com/repos/${AVO.repo}` and `/releases/latest`. `AVO.repo` is injected from `REPO` in `site/src/page.mjs:569`. The GitHub star count and release version on the page therefore come from the owner repo.
- `.github/workflows/pages.yml:36`: downloads the optional `site-media` release asset from `$GITHUB_REPOSITORY`, which is the fork, so the fork must create that release itself. `pages.yml:58`: deploys to the `github-pages` environment of whichever repository runs it.
- `.github/workflows/pages.yml:4-5, 41`: the site is built without videos when the `site-media` release does not exist.
- Rendered video copy shows the owner domain: `video/films/demo/copy/en.json:13` (other locale files at line 47, e.g. `fr.json:47`) and `video/films/film/web/scenes.js:883`.

### GitHub Actions and CODEOWNERS

- `.github/CODEOWNERS:1`: `* @msmahdinejad`. Every pull request in the fork requests review from the original owner's login. Replace this with the fork owner or delete the file.
- `.github/workflows/ci.yml` and `.github/workflows/release.yml` have no owner-specific URL, but the release job publishes a GitHub release from the repository it runs in, and the release body links to the owner's `CODE_SIGNING_POLICY.md` and `PRIVACY.md`: `.github/workflows/release.yml:241`.
- `.github/workflows/release.yml:173-200`: SignPath signing runs only when the repository variable `SIGNPATH_ENABLED` is `'true'`. The organisation, project and policy slugs come from repository variables (`release.yml:185-190`), which a fork does not inherit.
- `.github/workflows/release.yml:59-62`: release job validates packaged store listings and runs `scripts/browser_smoke.py` under xvfb.

### Signing identity and policy

- `CODE_SIGNING_POLICY.md:9-10`: names Mohammad Saleh Mahdinejad as committer, reviewer and release-signing approver, and links to `https://github.com/msmahdinejad`. This is a public statement that the original owner approves releases. A fork must not reuse it as its own policy.
- `.signpath/artifact-configuration.xml:9`: `product-name="Avorythm Live Translator"`; `:14`: `description-url="https://github.com/msmahdinejad/avorythm"`. The signing request is built from this file. SignPath's origin verification (`CODE_SIGNING_POLICY.md:5-6`) ties the signed binary to this repository.
- `CODE_SIGNING_POLICY.md:5`: "Avorythm's official Windows installer is built from this public repository". A rebranded fork must state its own name and must not claim to be the official build.
- `README.md` and the localized READMEs describe `-unsigned.exe` and SignPath status (`README.ru.md:65`). Keep those statements true for the fork.

### Other owner-only details

- `tests/extension.test.mjs:113` (see above) and `scripts/translate_store_listings.py:149-151`.
- `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `SUPPORT.md`, `SECURITY.md`: check for owner contacts before publishing. (Not inspected line by line in this map.)

### What a rebrand must change, in order

1. Rename product strings and `extension/manifest.json` `name`, `short_name`, `homepage_url` (line 16). Update `extension/_locales/*/messages.json` and the inline dictionaries. `scripts/check_i18n.mjs` fails until every locale is complete.
2. Replace the owner URL in every file listed above. Use one search: `grep -rn "msmahdinejad\|kbdbbedijheicmmnmoidamdaodjbhjje" --exclude-dir=.git`.
3. Generate a new `installer.iss` AppId, a new macOS `MACOS_BUNDLE_IDENTIFIER` (`scripts/build.py:13`), and a new `.signpath` product name if SignPath is used.
4. Create the fork's own Chrome Web Store item and set `CWS_EXTENSION_ID`, `CWS_PUBLISHER_ID` and the other secrets before enabling `CWS_AUTO_PUBLISH`.
5. Replace `CODEOWNERS`, `CODE_SIGNING_POLICY.md` and the SignPath variables, or remove them until the fork has its own signing setup.
6. Change `tests/extension.test.mjs:113` and any other test that asserts the homepage.
7. Keep the MIT license notice and attribution to the original author where the code is reused.

## Tech Debt

**Keyring service names carry old brand names:**
- Issue: legacy service names from earlier brands are kept so existing keys can be migrated. They include `Lingora`, `Dubira`, `Voxilyra` and `LingoDub`.
- Files: `src/avorythm/config.py:17-19` (current names), `src/avorythm/config.py:21-34` (legacy names, one tuple per provider), `src/avorythm/config.py:124-131` (migration loop).
- Impact: any rebrand adds another entry to the legacy list or breaks key discovery for users who installed an earlier build under a different name.
- Fix approach: add the fork's previous name to the tuple at `config.py:21-34` before renaming `KEYRING_SERVICES` at `config.py:17-19`. Keep the migration test at `tests/test_config.py:80`.

**Version number kept in many places:**
- Issue: the version is written by hand in `pyproject.toml`, `extension/manifest.json`, `installer.iss`, `assets/windows-version.txt`, `?v=` cache strings in three desktop HTML files and three browser test harness files, and `CHANGELOG.md` entries (`tests/test_version.py`).
- Impact: a missed one fails tests or the release job.
- Fix approach: follow `tests/test_version.py`, or replace that contract in Phase 2.

**Very large modules:**
- `extension/offscreen.js` (976 lines), `src/avorythm/gemini.py` (651), `extension/precise-pipeline.mjs` (596), `src/avorythm/jobs.py` (566), `extension/background.js` (531), `extension/player.js` (515).
- Impact: changes to audio, transcript or quota logic touch many branches at once.
- Fix approach: move pure helpers out before adding features; keep new code in a new module.

## Security Considerations

**Gemini API key sent in URL query string:**
- Risk: the key appears in request URLs, which can end up in browser network logs, proxies and error reports.
- Files: `extension/precise-pipeline.mjs:265` and `:371` (`...:generateContent?key=${encodeURIComponent(this.geminiKey)}`).
- Current mitigation: keys are held in `chrome.storage` in session mode by default (per `SECURITY.md`, "Extension trust boundary"). The calls go directly to `generativelanguage.googleapis.com`.
- Recommendations: move the key to a request header (for example `x-goog-api-key`) for these two calls, and keep the query form out of any new code.

**Local HTTP API on fixed port without a token:**
- Risk: any local process can call the desktop API. `POST /api/shutdown` stops the app (`src/avorythm/api.py:206-212`) with no token check.
- Files: `src/avorythm/__main__.py:122` (`uvicorn.Config(app, host="127.0.0.1", port=8765, ...)`), `src/avorythm/api.py:40` (`LOOPBACK_HOSTS`), `src/avorythm/api.py:92-93` (`TrustedHostMiddleware`), `src/avorythm/api.py:97-120` (`protect_local_api` middleware).
- Current mitigation: the middleware (`api.py:97-120`) rejects requests whose `Origin` header is not loopback, and `TrustedHostMiddleware` with `allowed_hosts=["127.0.0.1", "localhost"]` (`api.py:92-93`) limits the Host header. A request with no `Origin` header passes the origin check. `SECURITY.md` says not to expose port 8765.
- Recommendations: require a per-launch random token for state-changing `/api/*` routes (`api.py:170-226`, `:247`, `:206`), and do not rely on `Origin` alone.

**Owner-specific secrets and environment:**
- `.env.example` lists `GEMINI_API_KEY`, `GROQ_API_KEY` and `PROXY_URL` (names only, no values in the repo). `.gitignore` excludes `.env` and `.env.*`. No credentials were found in the tracked files during this map.

## Performance Bottlenecks

**Per-chunk audio handling in the offscreen document:**
- Problem: live translation processes 100 ms chunks (`src/avorythm/constants.py` `CHUNK_MS = 100`, `INPUT_RATE = 16_000`, `OUTPUT_RATE = 24_000`).
- Files: `extension/offscreen.js`, `extension/pcm-worklet.js`, `extension/core.mjs`.
- Cause: real-time audio at 16 kHz input and 24 kHz output; any blocking step delays dubbed output.
- Improvement path: measure with `tests/offscreen.test.mjs` and `scripts/player_smoke.py` before changing buffer sizes.

## Fragile Areas

**Store and release metadata:**
- Files: `scripts/check_store_listings.mjs`, `scripts/translate_store_listings.py`, `store-assets/LISTING.*.md` (79 files), `.github/workflows/release.yml:59-60`.
- Why fragile: one listing file is generated by a Python script that writes owner URLs (`translate_store_listings.py:149-151`) and must keep the same headings and link labels.
- Safe modification: change the source in `scripts/translate_store_listings.py`, then run `node scripts/check_store_listings.mjs`.
- Test coverage: `tests/extension.test.mjs` and `tests/publish-webstore.test.mjs` cover parts of this, not the generated text.

**Chrome update notice:**
- Files: `extension/update-notice.mjs`, `extension/background.js:426-427` (update event listeners), `tests/update-notice.test.mjs`, `tests/background-update.test.mjs`.
- Why fragile: the update flow depends on Chrome's update events and on `chrome.storage.local` keys `pendingUpdate` and `whatsNew`.
- Safe modification: keep the `isNewerVersion` comparison (`extension/update-notice.mjs:12`) as the single comparison point.
- Test coverage: covered by two test files.

## Dependencies at Risk

**Pinned runtime versions:**
- Files: `pyproject.toml:21-33` (`fastapi==0.165.0`, `google-genai==3.6.1`, `uvicorn==0.55.0`, `pywebview==6.2.1`, `numpy==2.4.6`, others).
- Risk: exact pins mean security fixes need a manual bump.
- Migration plan: use Dependabot (`.github/dependabot.yml` exists) and review each bump.

**Gemini model names in code:**
- Files: `src/avorythm/constants.py:3` (`LIVE_MODEL = "gemini-3.5-live-translate-preview"`), `:7` (`LIVE_VOICE_MODEL = "gemini-3.8-live"`), `:8` (`VOICE_MODELS`).
- Risk: the comment at `src/avorythm/constants.py:4` says the earlier live model "shuts down on 2026-11-17", a date that has already passed as of 2026-12-31. Confirm the current model before relying on these names. Preview model names change without notice.
- Migration plan: keep model constants in one file (done) and add a test that the chosen model is in `VOICE_MODELS`.

## Missing Critical Features

**Subscription or OAuth sign-in does not exist:**
- Problem: the desktop and extension flows authenticate with user-supplied API keys. `extension/manifest.json:11` allows `https://generativelanguage.googleapis.com/*` and `:12` allows `https://api.groq.com/*` as host permissions. No OAuth or account-login code was found in `src/avorythm` or `extension` during this map.
- Blocks: a login-based (subscription) flow for Claude, ChatGPT-style services, Grok or Gemini would need new host permissions, a token store, and changes to `src/avorythm/config.py` (keyring-based key storage, `config.py:56-155`).

## Test Coverage Gaps

**Browser media pipeline is not run on pull requests:**
- What's not tested: real browser capture and playback. `scripts/browser_smoke.py` runs only in the release workflow (`.github/workflows/release.yml:61-62`); `.github/workflows/ci.yml` does not run it.
- Files: `scripts/browser_smoke.py`, `.github/workflows/ci.yml`.
- Risk: regressions in `extension/offscreen.js` and `extension/player.js` reach a tag before they are caught.
- Priority: Medium.

**Large extension modules have few tests:**
- What's not tested: `extension/offscreen.js` (976 lines) has one `test(` call in `tests/offscreen.test.mjs`; `extension/player.js` (515 lines) has one in `tests/player.test.mjs`.
- Files: `extension/offscreen.js`, `extension/player.js`, `tests/offscreen.test.mjs`, `tests/player.test.mjs`.
- Risk: refactors break audio routing without a failing test.
- Priority: High.

**No coverage measurement:**
- What's not tested: nothing measures coverage. `pyproject.toml` has no coverage configuration.
- Risk: gaps like those above stay invisible.
- Priority: Low.

---

*Concerns audit: 2026-12-31*
