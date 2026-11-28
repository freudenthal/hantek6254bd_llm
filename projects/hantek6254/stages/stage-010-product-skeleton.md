# Stage 010 — product skeleton

**Status:** NOT STARTED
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

* [ ] The user picked a license. `decisions.md` §50 records it. `LICENSE` holds it.
* [ ] `uv sync` makes `hantek6254\.venv` with no error.
* [ ] `uv run pytest -q` passes with the scope unplugged. The result has a count and a runtime.
* [ ] The smoke test proves that a libusb backend loads from `libusb_package`.
* [ ] `THIRD_PARTY_NOTICES.md` names both upstream projects with their license texts (I-05).
* [ ] `specifications.md` §20 has the verification command and the build command.
* [ ] `testing.md` §20 lists the smoke test. G-04 is closed.
* [ ] The product commit and the `.llm` commit both start with `stage-010:`.

## New corrections

## Run log

## Mandatory actions for the next run

* Follow the Boot protocol in `.llm/readme.md`. Start at step 1 of the Initial plan.

## Optional fixes

* Add `ruff` as a development dependency for lint. It is not installed now.

## Open questions

* Which license does the user want? (Initial plan step 1.)
