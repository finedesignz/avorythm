# Testing Patterns

**Analysis Date:** 2026-12-31

## Test Framework

**Runner:**
- Python: pytest 9.2.0 with pytest-asyncio 1.5.0 (pinned in `[project.optional-dependencies] dev` in `pyproject.toml`).
  - Config: `[tool.pytest.ini_options]` in `pyproject.toml` (`testpaths = ["tests"]`, `asyncio_mode = "auto"`).
  - No `conftest.py` exists under `tests/`. Shared fakes live inside each test module.
- JavaScript: Node's built-in test runner (`node:test`) with `node:assert/strict`. No Jest, Vitest or Mocha. Requires Node 22 (`.github/workflows/ci.yml` `node-version: "22"`).
  - Config: none. Files are discovered by the shell glob `tests/*.test.mjs`.

**Assertion Library:**
- Python: plain `assert` statements (pytest rewriting).
- JavaScript: `node:assert/strict` (`import assert from 'node:assert/strict';` in `tests/update-notice.test.mjs`, `tests/offscreen.test.mjs`). Use `assert.equal`, `assert.deepEqual`, `assert.match`, `assert.doesNotMatch`.

**Run Commands:**
```bash
python -m pip install -e ".[dev]"            # install test + lint dependencies
python -m pytest -q                          # all Python tests (CI, every OS)
python -m pytest tests/test_jobs.py -q       # one Python module
node --test tests/*.test.mjs                 # all JS tests (CI)
node --test tests/update-notice.test.mjs     # one JS module
node --check extension/background.js         # syntax check of an extension file (CI runs it for every .js/.mjs)
node scripts/check_i18n.mjs                  # locale and _locales completeness
node scripts/check_store_listings.mjs        # Web Store listing coverage (all languages)
python -m ruff check src tests scripts/*.py  # lint
python -m mypy src                           # type-check
```
Run commands are taken from `.github/workflows/ci.yml` and `.github/workflows/release.yml`.

**Coverage:** Not configured. `pyproject.toml` has no `[tool.coverage]` section and no coverage command runs in CI.

## Test File Organization

**Location:**
- All tests live in a single top-level `tests/` directory. No co-located tests in `src/` or `extension/`.
- Python test modules import the package absolutely: `from avorythm.jobs import MediaJobManager, subtitle_entries, transcript_score` (`tests/test_jobs.py`).
- JS tests import source modules by relative URL: `import {createUpdateNotice, isNewerVersion} from '../extension/update-notice.mjs';` (`tests/update-notice.test.mjs`).
- Non-test helpers sit next to tests: `tests/fake-capture-worker.mjs` (imported by five suites, see Mocking).

**Naming:**
- Python: `test_<module>.py`, test functions `test_<behaviour>` (e.g. `test_release_versions_stay_aligned` in `tests/test_version.py:11`).
- JS: `<feature>.test.mjs` with kebab-case names matching the module (`tests/background-update.test.mjs`, `tests/precise-pipeline.test.mjs`, `tests/player-recovery.test.mjs`).

**Structure:**
```
tests/
├── test_<python module>.py          # 14 modules: api, audio, build, config, gemini, groq, jobs,
│                                    #   main, media, quota, recording, runtime, transcripts, version
├── <feature>.test.mjs               # 20 Node suites (21 .mjs files incl. helper): background, caption-track, credentials,
│                                    #   extension, i18n-check, offscreen, player*, precise-pipeline,
│                                    #   publish-webstore, recording-export, source-bridge, update-notice, ...
├── fake-capture-worker.mjs          # helper, not a suite
└── synchronized-player-e2e.test.mjs # end-to-end suite for the player
```

## Test Structure

**Python suite organization (`tests/test_jobs.py`):**
- Module-level fakes implement a `Protocol` or the minimal method set used by the code under test:
```python
class FakeTools:
    async def probe(self, source: Path) -> MediaInfo:
        return MediaInfo(2.0, True)
```
- `asyncio_mode = "auto"` means `async def test_...` functions run without a marker. Add `@pytest.mark.asyncio` only in a file that needs an explicit loop.
- Use `tmp_path` / `pytest` fixtures for filesystem work. Test WAV output is built with the stdlib `wave` module in the same file.

**Node suite organization (`tests/update-notice.test.mjs`):**
- Build a fake `chrome` object with a backing `store` map, `badges` array and `storage.local` get/set/remove, then inject it into the factory:
```js
function fakeChrome({version = '1.1.18', updateCheck = {status: 'no_update'}} = {}) {
  const store = {};
  const badges = [];
  return { store, badges, storage: {local: { async get(keys) {...}, async set(update) {...}, async remove(key) {...} }}, ...};
}
```
- Each `test('...', async () => {...})` block builds its own fake; there is no shared setup/teardown.
- Extension modules that touch `globalThis.chrome` at import time are exercised by assigning the global first (`globalThis.chrome = {runtime: {onMessage: {addListener(listener) {...}}}}` in `tests/offscreen.test.mjs`) and capturing the listener for manual invocation.

**Patterns:**
- Setup: construct fakes inline per test. No `beforeEach`.
- Teardown: Python relies on `tmp_path`; JS tests reset `globalThis.chrome` where needed.
- Assertions on source text: several JS tests read source files and regex-match them, e.g. `assert.match(app, new RegExp(`id="${id}"`))` and the homepage check in `tests/extension.test.mjs:113-121`. This pins markup and manifest values rather than behaviour. Update these when the manifest or HTML changes.

## Mocking

**Python:**
- Framework: hand-written fakes and `unittest.mock`-free stubs. Fakes are classes with only the methods the code calls (`FakeTools` in `tests/test_jobs.py`).
- Network: `tests/test_gemini.py` and `tests/test_groq.py` exercise the provider clients. Keep provider calls behind the `GeminiFileGateway` / `Narration` / `TextTranslation` types defined in `src/avorythm/gemini.py` and fake them in tests.
- Keyring: patch through pytest's `monkeypatch` on `avorythm.config.keyring.get_password` and `avorythm.config.keyring.set_password` (string targets, `tests/test_config.py:80-91`). The test `test_legacy_key_is_copied_to_current_keyring_service` covers migration from `LEGACY_KEYRING_SERVICES`.

**JavaScript:**
- Chrome APIs are replaced with plain objects. See `fakeChrome` in `tests/update-notice.test.mjs` and the `globalThis.chrome` stub in `tests/offscreen.test.mjs`.
- Remote endpoints: `scripts/publish-webstore.mjs` reads `CWS_API_BASE` and `CWS_TOKEN_URL` overrides (documented in its header at lines 1-12). `tests/publish-webstore.test.mjs` starts a `node:http` server on `127.0.0.1` port 0 (line 9-21) and points the overrides at it. Use the same pattern for any new network client.
- Audio worklets and recorders are stubbed in the test file itself (`worklet` and `reports` variables in `tests/offscreen.test.mjs`).

**What to Mock:**
- Chrome extension APIs (`chrome.runtime`, `chrome.storage`, `chrome.action`, `chrome.tabs`).
- The capture worker: `installCaptureWorker` from `tests/fake-capture-worker.mjs` is imported by `tests/capture-store.test.mjs`, `tests/live-turn-sync.test.mjs`, `tests/offscreen-replay.test.mjs`, `tests/precise-pipeline.test.mjs` and `tests/synchronized-player-e2e.test.mjs`. Reuse it rather than writing another worker stub.
- Gemini and Groq HTTP endpoints and the Chrome Web Store API.
- OS keyring, and `ffmpeg`/`ffprobe` through `MediaTools` (see `FakeTools` in `tests/test_jobs.py`).
- Time: inject `now` (the factory parameter in `extension/update-notice.mjs`).

**What NOT to Mock:**
- Pure transformation logic: `subtitle_entries`, `transcript_score` (`src/avorythm/jobs.py`), `isNewerVersion` (`extension/update-notice.mjs`). Test these directly with real inputs.
- The `wave` WAV writer and `numpy` audio math in `tests/test_audio.py`.

## Fixtures and Factories

**Test Data:**
- Inline objects and literal strings. No fixture files are checked in beyond the sample WAV bytes generated inside tests.
- Python builder pattern: `MediaInfo(2.0, True)` and `TranscriptionChunk(...)` constructed inline (`tests/test_jobs.py`, `tests/test_media.py`).

**Location:**
- Helpers defined at the top of each test module. The shared JS helper is `tests/fake-capture-worker.mjs`.
- Store listing fixtures are the real files `store-assets/LISTING.*.md`, validated in place by `scripts/check_store_listings.mjs`.

## Coverage

**Requirements:** None enforced.

**View Coverage:** Not available. Add `pytest-cov` and a `--cov` flag if coverage tracking is wanted; it is not installed today.

## Test Types

**Unit Tests:**
- Most Python modules have one test file each (`tests/test_config.py`, `tests/test_quota.py`, `tests/test_transcripts.py`).
- Most JS modules in `extension/` have a matching `tests/*.test.mjs`.

**Integration Tests:**
- Python: `tests/test_api.py` (12 test functions) uses `fastapi.testclient.TestClient` (line 8) against the app from `src/avorythm/api.py`. `tests/test_main.py` covers the entry point in `src/avorythm/__main__.py`.
- JS: `tests/precise-pipeline.test.mjs`, `tests/live-turn-sync.test.mjs`, `tests/offscreen-replay.test.mjs` drive multi-step pipelines with the fake capture worker.
- Build: `tests/test_build.py` (3 tests) asserts the canonical project version (`test_build_reads_the_canonical_project_version`, line 27), ffmpeg binary precedence (line 15) and macOS bundle metadata against the release version (line 33).

**E2E Tests:**
- `tests/synchronized-player-e2e.test.mjs` runs Gemini Live dubbed PCM and both transcripts through the player bridge, using the fake capture worker and a stubbed `setInterval` (lines 1-9). It runs under `node --test` like every other JS suite.
- `scripts/browser_smoke.py` runs real browser media pipelines. It is NOT run by `ci.yml`. It runs only in the release workflow: `xvfb-run -a python scripts/browser_smoke.py` after `python -m playwright install --with-deps chrome` (`.github/workflows/release.yml`, "Test real browser media pipelines").
- Other live-tool scripts in `scripts/` are manual: `scripts/smoke_gemini.py`, `scripts/credentials_smoke.py`, `scripts/player_smoke.py`, `scripts/verify_ai_pipeline.py`. They call external services and need real keys; do not add them to CI.

## Common Patterns

**Async Testing (Python):**
```python
async def test_example(tmp_path: Path) -> None:
    manager = MediaJobManager(...)   # construct with fakes
    job = await manager.create(...)
    assert job.status == "ready"
```
No decorator is needed because `asyncio_mode = "auto"` (`pyproject.toml`).

**Async Testing (JS):**
```js
test('description', async () => {
  const notice = createUpdateNotice(fakeChrome(), () => 1_000);
  await notice.onUpdateAvailable({version: '1.1.19'});
  assert.equal((await notice.status()).pending.version, '1.1.19');
});
```

**Error Testing (Python):**
Use `pytest.raises` with the specific exception class, e.g. `NoTranslationError` from `src/avorythm/gemini.py:151`:
```python
with pytest.raises(NoTranslationError):
    ...
```

**Error Testing (JS):** Use `assert.rejects` for async throws and `assert.throws` for sync ones (both used in `tests/capture-store.test.mjs`, `tests/precise-pipeline.test.mjs`, `tests/publish-webstore.test.mjs`). Message-handler errors are stable string codes such as `update_access_denied` and `update_not_ready` (`extension/background.js`); assert on the code, not the full message.

## Gaps to know about

- No coverage gate and no coverage report.
- `extension/offscreen.js` (976 lines) has one `test(` call in `tests/offscreen.test.mjs`, and `tests/offscreen-replay.test.mjs` has one more. It is also exercised by `tests/live-turn-sync.test.mjs`, `tests/precise-pipeline.test.mjs` and `tests/synchronized-player-e2e.test.mjs`. Read all five before changing it. `extension/background.js` (531 lines) is covered by `tests/background.test.mjs` (one test, which covers session-only key handling and tab capture) `tests/background-update.test.mjs` and `tests/credentials.test.mjs` (the main key-handling suite).
- Browser smoke tests run only on release tags.

---

*Testing analysis: 2026-12-31*
