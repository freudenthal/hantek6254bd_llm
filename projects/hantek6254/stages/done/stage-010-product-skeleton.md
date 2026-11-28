# Stage 010 — product skeleton

**Status:** COMPLETE
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `projects/hantek6254/readme.md` — all.
* `projects/hantek6254/specifications.md` — §20 Environment, build, and execution, §30 Directory
  layout.
* `projects/hantek6254/decisions.md` — §30, §40.
* `projects/hantek6254/invariants.md` — I-03, I-05.
* `projects/hantek6254/known-gaps.md` — G-04.

## Objective

Make the product repository `hantek6254\` into an installable Python package with a uv
environment, a test runner, and a verification command that passes with no hardware.

## Not in this stage

* No USB code. No device code. No GUI code.
* No Zadig and no driver change. Stage 030 does that.
* No end-user `README.md`. Stage 070 writes it, when a run command exists.

## Deliverables

Product files (6):

* `pyproject.toml` — package `hantek6254`, `src` layout, Python `>=3.12`. Runtime dependencies:
  pyusb, libusb-package, numpy, PyQt6, pyqtgraph. Development group: pytest.
* `.gitignore` — `.venv/`, `__pycache__/`, `*.egg-info/`, `.pytest_cache/`, `dist/`, `build/`.
* `LICENSE` — the license that the user picks.
* `THIRD_PARTY_NOTICES.md` — names libhantek6xx4 (BSD-2-Clause, Phil Vachon) and
  hantek6254bd-mac (MIT, Michael Rong). Gives the URL and the license text of each.
* `src/hantek6254/__init__.py` — `__version__ = "0.1.0"`.
* `tests/test_smoke.py` — imports the package, checks `__version__`, imports pyusb, gets a
  libusb backend from `libusb_package`, imports PyQt6 and pyqtgraph.

`.llm` files: `specifications.md` §20, `decisions.md` (license decision), `testing.md`,
`known-gaps.md`, `todo.md`, this file.

## Initial plan

1. Ask the user which license to use. Suggest MIT, because both upstream licenses are
   permissive. Record the answer in `decisions.md` §50.
2. In `hantek6254\`, run `uv init --package --name hantek6254 --python 3.12`. Then edit the
   result to match the deliverables. Remove files that uv makes and that the deliverables do
   not list (for example `README.md` and `.python-version`), or record why they stay.
   ASSUMPTION: uv makes `README.md` and `pyproject.toml` refers to it. If so, remove the
   reference.
3. Run `uv add pyusb libusb-package numpy PyQt6 pyqtgraph` and `uv add --dev pytest`.
4. Write `tests/test_smoke.py`. Verify that `libusb_package.get_libusb1_backend()` returns a
   backend that is not `None`. This proves that the DLL loads on Windows.
5. Fetch the two upstream license texts for `THIRD_PARTY_NOTICES.md`. Use the upstream
   repository files. Do not write the text from memory.
6. Run `uv run pytest -q` two times. Record the count and the runtime.
7. Set `specifications.md` §20: verification command `uv run pytest -q` (run in
   `hantek6254\`), build command `uv sync`.
8. Commit the product files by name: `stage-010: product skeleton`. `uv.lock` is also a product
   file; commit it.

## Acceptance criteria

* [x] The user picked a license. `decisions.md` §50 records it. `LICENSE` holds it.
* [x] `uv sync` makes `hantek6254\.venv` with no error.
* [x] `uv run pytest -q` passes with the scope unplugged. The result has a count and a runtime.
* [x] The smoke test proves that a libusb backend loads from `libusb_package`.
* [x] `THIRD_PARTY_NOTICES.md` names both upstream projects with their license texts (I-05).
* [x] `specifications.md` §20 has the verification command and the build command.
* [x] `testing.md` §20 lists the smoke test. G-04 is closed.
* [x] The product commit and the `.llm` commit both start with `stage-010:`.

## New corrections

## Run log

### 2026-11-28 — run 1

* Step 1: the user asked for "the most open license possible like MIT". MIT recorded in
  `decisions.md` §50. A public-domain license gives no gain, because the upstream MIT and
  BSD-2-Clause notices still apply to adapted code.
* Step 2: `uv init` made `README.md`, `.python-version`, and a `[project.scripts]` entry
  `hantek6254:main`. Removed `README.md`, the `readme` key, and the script entry (no `main`
  exists yet; stage 070 adds the run command).
* Deviation: `.python-version` stays, pinned to `3.12`. Without it, `uv add` made `.venv` with a
  uv-managed CPython 3.13.15. With the pin, `.venv` uses the global Python 3.12.0. The product
  commit has 8 files, not 6: `.python-version` and `uv.lock` are the extra files.
* Deviation: `pyproject.toml` declares `license = "MIT"` and `license-files`. The first `uv add`
  failed with "`project.license-files` glob `LICENSE` did not match any files", because
  `LICENSE` did not exist yet. Wrote `LICENSE` first, then `uv add` passed.
* Step 3: locked pyusb 1.3.1, libusb-package 1.0.30.1, numpy 2.5.5, PyQt6 6.12.1, pyqtgraph
  0.14.0, pytest 9.2.0.
* Step 5: fetched both license texts from GitHub. hantek6254bd-mac `LICENSE` at commit
  `f5476978`. libhantek6xx4 has no license file; its BSD-2-Clause text is in the "License"
  section of `README.md` at commit `8a036d71`. The `LICENSE` body was compared by `diff` with the
  upstream MIT body: equal except the copyright line.
* Step 6: `uv run pytest -q` two times, scope unplugged: 3 passed in 0.86 s (wall 2.42 s); 3
  passed in 0.80 s (wall 1.71 s). I-01 grep: no match.
* Step 8: product commit `3d28887` "stage-010: product skeleton". No Claude co-author line, as
  the hard rules require.

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

* Add `ruff` as a development dependency for lint. It is not installed now.

## Open questions

* Answered 2026-11-28: MIT. See `decisions.md` §50.
