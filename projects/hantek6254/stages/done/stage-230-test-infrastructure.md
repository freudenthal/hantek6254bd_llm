# Stage 230 — Test infrastructure

**Status:** COMPLETE
**Updated:** 2026-12-03
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `todo.md`, `corrections.md`.
* `invariants.md` (I-03, I-04).
* `testing.md` §10 Verification method and §20 Check registry (19 KB; read §20 only at
  step 7, with `sed -n` on the section).
* Product, read at the step that changes them: `tests/test_gui.py` lines 1–100 (fixtures),
  `tests/test_state.py` lines 1–60, `tests/test_controls.py` lines 1–30,
  `tests/test_launcher.py` lines 1–40, `tests/test_zoom.py` lines 1–25 and 110–135,
  `tests/test_generator_panel.py` lines 1–60, `tests/test_generator.py` lines 1–20,
  `tests/test_scope.py` (the `make_scope` and `writes` helpers), `tests/fake_usb.py`.
* Boot read: about 21 KB at the 2026-12-03 sizes (without the product test files).

## Objective

The tests pass, but some of the protection is by chance. A model that adds a test can break
it with no failure. Make the shared test set-up one module, make I-03 a rule that the code
enforces for every test, and remove the one test that depends on the speed of the PC. No
product source change (`src\` stays as it is). The test count stays 438 or grows.

Found in the backlog review of 2026-12-03 (line numbers of that date):

* No `tests/conftest.py`. `QT_QPA_PLATFORM=offscreen` is set in 6 files
  (`test_controls.py` 5, `test_generator_panel.py` 9, `test_gui.py` 11,
  `test_launcher.py` 9, `test_state.py` 10, `test_zoom.py` 5). A `qapp` fixture is defined in
  `test_controls.py` 19, `test_gui.py` 36, `test_launcher.py` 28, `test_state.py` 23.
  `wait_until` is defined in `test_gui.py` 40 and `test_state.py` 27.
* Test files import other test files: `test_generator.py` 15 (`from test_scope import
  make_scope, writes`), `test_generator_panel.py` 18 and `test_zoom.py` 20 (`from test_gui
  import …`, also the fixtures). A change in `test_gui.py` can break three files.
* The I-03 guard (`usb.core.find` raises) is an autouse fixture in `test_gui.py` 24–32
  only. The other files rely on the scratch script `i03.py` that a model runs by hand
  (finding i03-not-enforced).
* `make_window` (`test_gui.py` 50–66) calls `deleteLater()` and one `processEvents()`.
  Deferred deletes need `QCoreApplication.sendPostedEvents(None,
  QEvent.Type.DeferredDelete)`; a window can live into the next test.
* `test_run_frame_rate` (`test_gui.py` 413–420) measures wall-clock frames per second and
  asserts 25–31. It depends on the PC load. `AcquisitionWorker` takes `clock`
  (`gui/worker.py` 107), so the 1/30 s cap can be tested on a fake clock.
* `test_zoom.py` 119 changes the pyqtgraph option `mouseRateLimit` and restores it in its own
  fixture. No guard restores the pyqtgraph options after a test that fails before the
  restore.
* `tests/fake_usb.py` `FakeDevice`: a control IN with no scripted reply returns zeros, and a
  bulk read with an empty queue returns zeros (lines 57, 72). A test that forgets a reply
  passes on zeros.

## Not in this stage

* Any file in `hantek6254\src\`. If a test needs a product change, stop and record it in
  **Open questions**.
* Lint and type tools (backlog 240; the user decides).
* New behaviour tests. Only move, merge, or make strict the tests that exist, and add the
  fake-clock test and the guard tests.
* The instruments in `.llm/instruments/` (backlog 330, 390).

## Deliverables

* `tests/conftest.py`:
  * `os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")` before any Qt import.
  * Session `qapp` fixture (one `QApplication`).
  * Autouse I-03 guard for all tests: `usb.core.find` raises `AssertionError("I-03: …")`.
    A test that passes its own finder (`test_transport.py`) is not affected; check that
    `test_smoke.py::test_libusb_backend_loads` does not call `usb.core.find`.
  * Autouse guard that saves the pyqtgraph config options before each test and restores
    them after.
* `tests/helpers.py` (one helper module, not a test file): `wait_until`, the window
  factory and its teardown (close, `deleteLater`, `sendPostedEvents` for deferred delete),
  `Plug`, `single`, `make_scope`, `writes`, and any other helper that two files share.
  Fixtures that two files share go in `conftest.py`.
* No `from test_… import` in any test file. The local `qapp` and `wait_until` copies and the
  six `QT_QPA_PLATFORM` lines go.
* `test_run_frame_rate` replaced by a fake-clock test: a worker with a scripted clock and a
  simulated device sends at most one frame per 1/30 s and sends the pending frame when the
  interval has passed. The wall-clock frame rate stays checked by `guishot` (20–31/s).
* `FakeDevice(strict=False)`: with `strict=True` an unscripted control IN reply or an empty
  bulk queue raises `AssertionError`. `scope_device()` and the transport and scope tests use
  `strict=True` where they pass with it; record the tests that need `strict=False`.
* Two guard tests: a test that calls `usb.core.find` gets the I-03 error (use
  `pytest.raises`); the pyqtgraph option guard restores a changed option.
* `testing.md` §10 (I-03 is enforced by `conftest.py`; `i03.py` is not needed) and §20 (the
  new counts, `conftest.py` and `helpers.py` rows). `invariants.md` I-03 check text.
* Records: `todo.md`, `measurements`, the stage file, the root `readme.md` row.

## Initial plan

1. Boot. Baseline `uv run pytest -q` in `hantek6254\` (count and time). Write
   `.llm/scratch/stage-230/counts.py` (collected tests per file, as stage 210 did; C-01) and
   save its output.
2. Write `conftest.py` with the I-03 guard only. Run the suite. A failure shows a test that
   reaches `usb.core.find`: fix the test (pass a fake finder), not the guard.
3. Move `qapp`, the offscreen line, and the pyqtgraph guard to `conftest.py`. Remove the
   local copies. Run the suite after each file.
4. Write `helpers.py`. Change the three importing files and the files with local copies.
   Run each test file alone (`uv run pytest -q tests/test_zoom.py` and so on, all 17): each
   must pass alone. Run the full suite.
5. Window teardown with deferred delete. Replace `test_run_frame_rate` with the fake-clock
   test. Add the two guard tests.
6. `FakeDevice(strict=...)`. Switch the scripted tests to strict where they pass.
7. Run the full suite 3 times, then in reverse file order (`pytest-randomly` is not in
   `uv.lock` on 2026-12-03): `uv run pytest -q $(ls tests/test_*.py
   | sort -r)`. Rerun `counts.py`. Update `testing.md` and `invariants.md`.
8. Run `guishot` (no scope needed) to keep the wall-clock frame-rate check. Records. Commit
   the product (`tests\` only), then `.llm`. Delete `.llm/scratch/stage-230/`.

## Acceptance criteria

* [x] `tests/conftest.py` and `tests/helpers.py` exist. `git grep -n "from test_" -- tests`
      and `git grep -n "QT_QPA_PLATFORM" -- tests` find only `conftest.py`.
* [x] `git grep -n "def qapp\|def wait_until" -- tests` finds one definition of each.
* [x] A new test proves that a test that calls `usb.core.find` fails with the I-03 error.
      `uv run pytest -q` passes with no other guard.
* [x] Each of the 17 test files passes alone, and the full suite passes in reverse file
      order.
* [x] `test_run_frame_rate` is gone; a fake-clock test checks the 1/30 s cap. `guishot`
      PASS.
* [x] `FakeDevice(strict=True)` raises on an unscripted reply; the tests that need
      `strict=False` are listed in the run log.
* [x] `uv run pytest -q`: count ≥ 438, 3 runs pass. `git diff --stat` in `hantek6254\`
      shows `tests\` only.
* [x] `testing.md` §10, §20 and `invariants.md` I-03 match; `counts.py` prints `OK` for
      every file.

## New corrections

## Run log

### Run 2026-12-03 (claude-opus-5-5)

* **Did:** Gate: stage 220 COMPLETE. Baseline `uv run pytest -q`: 438 passed in 13.48 s.
  `counts.py` (scratch): 17 files OK. Step 2: `conftest.py` with the I-03 guard only: 438
  passed, no test reaches `usb.core.find`; the `test_gui.py` guard removed. Steps 3–4:
  `conftest.py` has the offscreen line, the session `qapp`, the pyqtgraph option guard,
  `make_window` and `app_env`; `helpers.py` has `wait_until`, `close_windows` (close,
  `deleteLater`, `sendPostedEvents(None, DeferredDelete)`), `pyqtgraph_options`, `Plug`,
  `single`, `Clock`, `make_scope`, `writes`. Local copies out of `test_gui`, `test_state`,
  `test_controls`, `test_launcher`, `test_zoom`, `test_generator_panel`, `test_scope`;
  `test_generator.py` imports `helpers`. Unused imports removed (`test_gui` `sys`,
  `test_controls` `QApplication`, `test_scope` `finder_for`, `Transport`). Step 5:
  `test_frame_rate_cap_on_a_fake_clock` in place of `test_run_frame_rate`: the worker runs
  in the test thread, the test calls its timer slot, the clock moves 1 ms per tick for 1 s:
  30 frames, the first at 0.001 s (the first frame after open is dropped, G-18), each gap
  1/30 s to 1/30 s + 1 ms, the frames sent are the polled frames in order. Guard tests in
  `test_smoke.py`. Step 6: `FakeDevice(strict=False)`; trial with `scope_device()` strict:
  63 failed, one cause: control IN 0xA2 0x1B00 (amplitude table) not scripted, the zeros
  meant "no signature, x1". `scope_device()` now scripts that blank table and is strict by
  default; then all pass. Every test makes its fake device through `scope_device()`, so no
  test needs `strict=False`.
* **Deviations from the initial plan:** `app_env` was also in two files: it moved to
  `conftest.py`. The guard tests and a strict-device test are in `test_smoke.py` (3 → 6
  tests), not in a new file, so the file count stays 17. `test_state.py` keeps its
  `windows` fixture as a wrapper of `make_window` (it waits for `device_ready`, not for a
  message). My first expected frame count was 29 (an arithmetic error); the run gave 30 and
  the test asserts 30. C-01 slip: one edit script went through a Bash heredoc and the
  backslashes changed; its assert stopped it before a write, and I wrote it again with the
  Write tool. `sed -i` and the edit scripts saved some test files with LF; the index is LF,
  so git shows no line-ending change. Optional fix (`gui` marker): not done.
* **Verification:** `uv run pytest -q`: 441 passed in 10.50, 10.09 and 10.15 s; reverse
  file order 441 passed in 9.95 s; each of the 17 files passes alone. `counts.py`: 17 files
  OK, 441. `grep -rn` in `tests`: `from test_` nothing; `QT_QPA_PLATFORM` only
  `conftest.py`; one `def qapp` (`conftest.py`), one `def wait_until` (`helpers.py`).
  `guishot`: Run 57 frames in 2.00 s = 28.5 frames/s, PASS. I-01 grep: no match.
  `git diff --stat` in `hantek6254\`: `tests\` only (10 files changed, 2 new).
* **Stopped because:** complete.

## Mandatory actions for the next run

* None: the stage is complete. A new test uses `conftest.py` and `helpers.py`; it must not
  import a test file.

## Optional fixes

* Mark the slow GUI tests (`@pytest.mark.gui`) and register the marker, with no change to
  the verification command.

## Open questions

* None.
