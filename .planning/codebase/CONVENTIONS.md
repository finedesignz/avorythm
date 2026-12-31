# Coding Conventions

**Analysis Date:** 2026-12-31

## Naming Patterns

**Files:**
- Python modules: lowercase single words under `src/avorythm/` (`jobs.py`, `gemini.py`, `groq.py`, `quota.py`, `constants.py`). Python tests mirror them as `tests/test_<module>.py` (`tests/test_jobs.py`, `tests/test_gemini.py`).
- Extension JavaScript: lowercase kebab-case `.js` for entry scripts and `.mjs` for ES modules under `extension/` (`extension/background.js`, `extension/update-notice.mjs`, `extension/precise-pipeline.mjs`, `extension/capture-store.mjs`). Tests are `tests/<module>.test.mjs` (`tests/update-notice.test.mjs`, `tests/precise-pipeline.test.mjs`).
- Build and maintenance scripts: `scripts/*.py`, `scripts/*.mjs`, `scripts/*.ps1` (`scripts/build.py`, `scripts/publish-webstore.mjs`, `scripts/check_i18n.mjs`). Mixed casing exists (`scripts/check_i18n.mjs` uses snake_case; `scripts/publish-webstore.mjs` uses kebab-case). Follow the neighbouring file when adding one.
- Desktop/help localization JSON: `localization/<locale>.json` (present: `ar, de, en, fr, it, ru`). Chrome extension strings: `extension/_locales/<lang>/messages.json`. Store listings: `store-assets/LISTING.<locale>.md`.
- Markdown docs at repo root are UPPERCASE (`README.md`, `CHANGELOG.md`, `SECURITY.md`); localized READMEs use `README.<locale>.md` (`README.zh-CN.md`, `README.fa.md`, etc.).

**Functions (Python):**
- `snake_case` throughout: `subtitle_entries`, `transcript_score`, `api_key_problem` (`src/avorythm/jobs.py`, `src/avorythm/config.py`).
- Private helpers are prefixed with a single underscore: `_project_version` and `_write_macos_bundle_metadata` in `scripts/build.py`, `_is_loopback_origin` used in `src/avorythm/api.py`.
- Route handlers are nested inside a factory function and named by their action: `shutdown` in `src/avorythm/api.py` under `@app.post("/api/shutdown")`.

**Functions (JavaScript):**
- `camelCase`: `createUpdateNotice`, `isNewerVersion`, `versionParts` (`extension/update-notice.mjs`).
- Factories use a `create*` prefix and take dependencies as default parameters so tests can inject fakes: `createUpdateNotice(chromeApi = globalThis.chrome, now = () => Date.now())` at `extension/update-notice.mjs`.
- Exported pure helpers are preferred for testable logic (`export function isNewerVersion` at `extension/update-notice.mjs`).

**Variables and constants:**
- Python module constants are `UPPER_SNAKE_CASE` and live in `src/avorythm/constants.py` (`LIVE_MODEL`, `VOICE_MODELS`, `INPUT_RATE`, `SUPPORTED_LANGUAGES`) and `src/avorythm/config.py` (`KEYRING_SERVICES`, `LEGACY_KEYRING_SERVICES`, `KEYRING_USER`).
- JS module constants are `UPPER_SNAKE_CASE` for true constants (`WHATS_NEW_TTL_MS`, `CHANGELOG_URL`, `DEFAULT_API`, `REQUEST_TIMEOUT_MS` in `scripts/publish-webstore.mjs`). Cache keys use dotted lowercase strings (`'avorythm.gh.v2'` in `site/src/js/40-github.js`).

**Types (Python):**
- Dataclasses for records: `@dataclass` with `field(...)` and `asdict` (see imports in `src/avorythm/jobs.py`). `typing.Protocol` for injected collaborators (`from typing import Literal, Protocol` in `src/avorythm/jobs.py`).
- Literal unions are used for closed sets (`Literal[...]` in `src/avorythm/jobs.py`).

**Types (JavaScript):** No TypeScript. Types are documented by example and validated by tests.

## Code Style

**Python formatting:**
- Line length 100 (`[tool.ruff] line-length = 100` in `pyproject.toml`).
- Target `py311` (`[tool.ruff] target-version`); `requires-python = ">=3.11,<3.14"` in `pyproject.toml`.
- Every module starts with `from __future__ import annotations` (e.g. `src/avorythm/jobs.py`, `src/avorythm/constants.py`, `tests/test_jobs.py`).
- Four-space indent for `*.py` and `*.ps1` (`.editorconfig` `[*.py] indent_size = 4`).

**JavaScript formatting:**
- Two-space indent, LF, UTF-8, final newline, trailing whitespace trimmed (`.editorconfig` `[*]`).
- Single quotes for strings and semicolons at statement ends (`extension/update-notice.mjs`, `tests/update-notice.test.mjs`).
- Compact object literals without inner padding for destructuring and short objects: `{text}`, `{status: 'no_update', version: ''}`, `{pendingUpdate = null, whatsNew = null}` (`extension/update-notice.mjs`).

**Editor config:** `.editorconfig` at repo root (`root = true`). There is no Prettier or Biome config in the repository.

**Linting:**
- Python: Ruff with rule sets `E, F, I, UP, B, SIM` (`[tool.ruff.lint] select` in `pyproject.toml`). Run as `python -m ruff check src tests scripts/*.py` (`.github/workflows/ci.yml`).
- Python types: mypy with `disallow_untyped_defs = true`, `warn_return_any = true`, `packages = ["avorythm"]` (`[tool.mypy]` in `pyproject.toml`). Run as `python -m mypy src`. Every new function in `src/avorythm` needs annotations.
- JavaScript: no ESLint. Syntax is checked with `node --check` over `extension/*.js` and `extension/*.mjs` (`.github/workflows/ci.yml`, "Validate extension JavaScript").
- Ad-hoc validators replace a linter: `scripts/check_i18n.mjs` (locale coverage) and `scripts/check_store_listings.mjs` (store listing coverage).

## Import Organization

**Python order (as used in `src/avorythm/jobs.py`):**
1. `from __future__ import annotations`
2. Standard library imports, one per line for plain modules (`import asyncio`, `import json`), then `from` imports (`from collections.abc import ...`, `from dataclasses import ...`).
3. Blank line, then first-party relative imports (`from .config import ConfigStore, api_key_problem`, `from .constants import (...)`, `from .gemini import ...`).
- The package is imported relatively inside `src/avorythm`, and absolutely from tests (`from avorythm.jobs import ...` in `tests/test_jobs.py`).
- Ruff `I` (isort) enforces this order.

**JavaScript:**
- Node built-ins use the `node:` prefix: `import assert from 'node:assert/strict';`, `import test from 'node:test';` (`tests/update-notice.test.mjs`), `import {fileURLToPath} from 'node:url';` (`scripts/check_i18n.mjs`).
- Relative module imports include the extension: `import {createUpdateNotice} from './update-notice.mjs';` (`extension/background.js`).
- No path aliases are configured.

**Path Aliases:** None.

## Error Handling

**Python:**
- Define domain exceptions as named classes next to the code that raises them: `class NoTranslationError(TimeoutError)` in `src/avorythm/gemini.py:151`. In JS scripts the equivalent is `export class StoreError extends Error {}` in `scripts/publish-webstore.mjs:23`. Raise specific errors, never bare `Exception`.
- HTTP errors surface through FastAPI: `raise HTTPException(503, "application shutdown is unavailable")` in `src/avorythm/api.py`. Non-loopback origins get a JSON 403 from middleware in `src/avorythm/api.py` (`protect_local_api`).
- Optional keyring failures are swallowed explicitly with `contextlib.suppress(keyring.errors.KeyringError)` in `src/avorythm/config.py`. Use `suppress(...)` for expected, named exceptions instead of `try/except: pass`.

**JavaScript:**
- Fire-and-forget background tasks swallow errors with a `.catch(() => {})` suffix: `updates.onInstalled(details).catch(() => {})` in `extension/background.js`.
- Remote calls fail soft and return a typed status object rather than throwing: `check()` returns `{status: 'error', version: ''}` in `extension/update-notice.mjs`.
- Message handlers throw `Error` with a stable machine code string, e.g. `throw new Error('update_access_denied')` and `throw new Error('update_not_ready')` in `extension/background.js`. Keep the code strings lowercase snake_case so the popup can match them.
- Only credential and update messages check the sender (`!sender.url?.startsWith(chrome.runtime.getURL(''))` in `extension/background.js`). Other background messages, including `bridge-state`, `download`, `start`, `stop` and `media-control`, do not.

## Logging

**Framework:** No logging framework is used. A search of `src/avorythm/*.py` finds no `logging` import and no `print(` calls. Uvicorn logging is set to warning level in `src/avorythm/__main__.py` (`uvicorn.Config(app, host="127.0.0.1", port=8765, log_level="warning")`).

**Patterns:**
- Surface problems to the user through state fields and error codes, not logs (see the `status` and `pending` fields returned by `extension/update-notice.mjs`).
- Never log API keys or the contents of `keyring` values. Keys are read with `keyring.get_password` in `src/avorythm/config.py` and kept in the OS keyring.

## Comments

**When to Comment:**
- Comment the *why* above non-obvious behaviour, especially model and API constraints. Examples: the model-deprecation note above `LIVE_VOICE_MODEL` in `src/avorythm/constants.py`, and the Chrome-update rationale at the top of `extension/update-notice.mjs` ("It makes no network request of its own").
- Keep long prompts as named constants with a comment (`VOICE_READER_INSTRUCTION` in `src/avorythm/constants.py`).
- Script headers document usage and env vars (see `scripts/publish-webstore.mjs` lines 1-12 and `scripts/check_i18n.mjs` lines 1-12).

**JSDoc/TSDoc:** Not used. Scripts use `//` header blocks instead.

**Docstrings (Python):** Not a dominant pattern in `src/avorythm`; rely on type annotations and named functions.

## Function Design

**Size:** No hard limit. The largest modules are `extension/offscreen.js` (976 lines), `src/avorythm/gemini.py` (651 lines), `extension/precise-pipeline.mjs` (596 lines), `src/avorythm/jobs.py` (566 lines). Prefer adding a helper module to growing files instead of extending these further.

**Parameters:**
- Inject collaborators through parameters with defaults (`chromeApi`, `now` in `extension/update-notice.mjs`; `ConfigStore`, `MediaTools` in `src/avorythm/jobs.py`). Tests pass fakes (`class FakeTools` in `tests/test_jobs.py`).
- Keyword-only arguments are not an enforced convention; use them when a function has more than three optional flags.

**Return Values:**
- Python returns typed values; route handlers return plain `dict[str, bool]` or dict payloads (`return {"ok": True}` in `src/avorythm/api.py`).
- JS returns plain objects with an `ok` flag for message responses: `sendResponse({ok: true, ...await updates.status(), blocked: ...})` in `extension/background.js`.

## Module Design

**Exports:** Named exports only in JS (`export function`, `export const` in `extension/update-notice.mjs`, `site/src/languages.mjs`). Python exposes names through the module; `src/avorythm/__init__.py` is the package root.

**Barrel Files:** Not used. Import from the concrete module (`from .gemini import ...`, `import {createUpdateNotice} from './update-notice.mjs'`).

## Platform-specific rules

- Windows-only artifacts: the ICO icon must not ship in the Chrome package. The release job enforces this (`.github/workflows/release.yml`, "Windows-only ICO must not be included").
- Manifest version must equal the Python package version and the release tag (`pyproject.toml` `version = "1.1.21"`, `extension/manifest.json` `"version": "1.1.21"`, `installer.iss` `MyAppVersion`). Bump all three together. `tests/test_version.py::test_release_versions_stay_aligned` (line 11) asserts this alignment.
- Localized copy: UI strings need a key in every locale block of the inline dictionaries, and manifest `__MSG_*__` keys need every `extension/_locales` folder (see CONTRIBUTING.md; checked by `scripts/check_i18n.mjs`). Store listings need every language in `scripts/check_store_listings.mjs`.

---

*Convention analysis: 2026-12-31*
