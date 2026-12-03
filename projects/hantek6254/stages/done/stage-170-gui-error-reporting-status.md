# Stage 170 — GUI error reporting and calibration status

**Status:** COMPLETE
**Updated:** 2026-12-03
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `todo.md`, `corrections.md` (C-01, C-03).
* `invariants.md` I-01, I-03, I-04.
* `decisions.md` §110 Launcher, §140 Generator panel. Read these two sections only.
* `systems/gui.md` "Threads and signals"; in "Inputs and outputs" the items "Status bar",
  "`main(argv)`" and "Stage 110".
* `testing.md` §10.
* The run logs of stages 150 and 160 (`stages/done/`): the name of the calibration file error
  and the change in `worker.py` `open_device()` and in `app.py`.
* Product. Read these parts before you edit. The line numbers are from 2026-11-29, before
  stages 140–160; find the code by name.
  * `gui/launcher.py` `setup_log()`, `report_error()` (100–123).
  * `gui/app.py` `main()`, `gui_main()` (77–150).
  * `gui/worker.py` `opened` (44), `open_device()` (83–109), `_lose()`, `_handle()`
    (188–204).
  * `gui/window.py` signal connections (93–114), status bar (221–232), `_on_opened()`,
    `_on_closed()`, `_on_failed()` (449–484).
  * `tests/test_gui.py` `make_window`, `test_open_error_shows_and_disables_buttons`,
    `test_app_opens_record_argument`; `tests/test_launcher.py` fixtures `local`, `boxes`,
    `test_gui_main_reports_an_error_at_start`.
* Boot read: about 30 KB of 40 KB (readme, todo, corrections, this file, and the sections and
  run logs above).

## Objective

Make faults visible and survivable in the GUI. Now (2026-11-29):

* Only `gui_main()` (the windowless shortcut) sets `sys.excepthook` (`app.py:140-143`).
  `main()`, the `uv run hantek6254` entry, sets none. PyQt6 then aborts on an exception in a
  slot. `closeEvent` does not run, so the worker does not switch the generator off
  (`worker.py:161-165`, decision §140).
* `report_error()` runs `box.exec()`, a nested event loop, with no guard
  (`launcher.py:113-123`). `frame_ready` comes up to 30 times a second (`worker.py:240`), so
  an exception in `_on_frame` opens a new box at each frame.
* No open, lose or fail event goes to the log. The only log calls are "Start", "Exit"
  (`app.py:138`, `149`) and the unexpected error (`launcher.py:117`). `main()` sets up no log.
* `message_label` is a plain `QLabel` with stretch 1 (`window.py:226-232`). A long message
  (`DeviceNotFound` and the Zadig hint, about 260 characters) makes the window minimum wider.
  After `closed`, `fps_label` and `trigger_label` keep the last live values
  (`window.py:457-463`).
* The user cannot see if the zero trim, gain match and volts correction are in use. A missing
  file or a file of another scope gives no correction and no message
  (`calibration.py:541-550`). `opened` carries only the rate (`worker.py:44`, `109`).

After this stage: one error box at a time, and acquisition stops before it opens. Both entries
write the log and set the hook. Device events go to the log, with repeats collapsed. The
message label cannot widen the window. The status bar shows `Cal: zero gain volts`.

## Not in this stage

* Changes to `acquisition/interface.py` and `acquisition/simulated.py`. The worker reads the
  calibration objects with `getattr`, so the simulated device shows `Cal: - - -`.
* The device id in the window title, a device information dialog.
* The legend icon of an off channel, the elide of the "Replay: <name>" state label (`guilive`
  check 12 reads that text), the ground marker. They stay optional fixes of stages 090 and 115.
* The window state file (stage 180).
* README and the full `systems/gui.md` refresh (stage 210). README:68-70 says that only the
  shortcut writes the log; stage 210 corrects it.
* A `conftest.py` USB guard (backlog 230).
* Any USB access or bench run.

## Deliverables

* Product (6 files):
  * `gui/launcher.py`: one hook builder for both entries, for example
    `install_hook(path) -> hook`. The hook writes the traceback to the log, prints it to
    stderr, and calls `report_error()`. `report_error()`:
    * A module-level guard: while a box is open, a new error goes to the log only.
    * A box only on the GUI thread (`QThread.currentThread() is app.thread()`). On another
      thread: the log only.
    * A stop action before the box, for example `launcher.on_error` (default `None`), which
      `main()` sets to `window.request_stop.emit`. Ignore an exception of the action.
  * `gui/app.py`: `main()` calls `launcher.setup_log()` and sets the hook before it makes the
    `QApplication`. It sets the stop action after it makes the window. `gui_main()` uses the
    same hook builder. Keep the stage 160 handling of a calibration file error.
  * `gui/worker.py`: `CalStatus` (frozen dataclass): `device_id`; for zero, gain and volts the
    entry count (0 = not in use) and the path (`None` = no path); `generator` (bool).
    `cal_status(device)` reads `getattr(device, name, None)` for `zero_trim`, `gain_match`,
    `volts_cal`, `zero_trim_path`, `gain_match_path`, `volts_cal_path`, `device_id`, and
    `len()` of each object (0 if `None`). `generator` is
    `getattr(volts_cal, "generator", None) is not None` (stage 140). `opened =
    pyqtSignal(float, object)`; `open_device()` emits `opened(rate, cal_status(device))`.
    Update the module docstring.
  * `gui/window.py`:
    * `_on_opened(rate, cal=None)`: a new status-bar label `cal_label`. Text
      `Cal: zero gain volts`; a word becomes `-` when its count is 0. Tooltip: the device id;
      for each file "in use (N entries)", "no file", or "not used (another scope or empty)",
      and the path; "generator trim: yes / no".
    * Log with `logging.getLogger("hantek6254")` (the same logger as `launcher.log`):
      `opened` at INFO (rate, device id, cal text), `closed` and `failed` at WARNING.
      Repeats: a line equal to the last logged line only counts. The next different line,
      or the close, first writes "The last message repeated N times."
    * `message_label` becomes an elided label (a `QLabel` subclass): `text()` and the tooltip
      give the full text, the paint shows the text elided at the label width, and the
      horizontal size policy is `Ignored`, so the label cannot widen the window.
    * `_on_closed()` also clears `fps_label`, `trigger_label` and `cal_label`.
  * `tests/test_gui.py`: tests for AC1 and AC3–AC6. `test_app_opens_record_argument` sets
    `LOCALAPPDATA` to `tmp_path`, keeps `sys.excepthook` (monkeypatch), and removes the log
    handlers after.
  * `tests/test_launcher.py`: the guard (a second error while the box is open: one box, two
    log entries), another thread (log, no box), the stop action runs before the box, and
    AC2.
* Records (not counted, as in stage 140): `systems/gui.md` (the signal line
  `opened(rate, cal)` and the status bar item only), `todo.md`, this file.

## Initial plan

1. Boot. Confirm in `todo.md` that stage 160 is COMPLETE (it changes the worker open path).
   If not, stop and ask the user. Baseline `uv run pytest -q` in `hantek6254\`. Record the
   count and time.
2. `launcher.py`: hook builder, guard, GUI thread check, stop action, with tests in
   `test_launcher.py`. `test_gui_main_reports_an_error_at_start` must still give 2 boxes
   (two errors one after the other).
3. `app.py`: `main()` sets up the log, the hook and the stop action. Fix
   `test_app_opens_record_argument`. Test AC2.
4. The slot exception test (AC1) in `test_gui.py`. Set the hook first.
5. `worker.py` `CalStatus` and `opened(float, object)`; `window.py` `cal_label` and the new
   `_on_opened()`. Tests for AC6.
6. `window.py`: log events and repeat count (AC3), elided label (AC4), cleared labels (AC5).
7. `uv run pytest -q`; the same with `usb.core.find` patched to raise (I-03); the I-01 grep.
   Run `guishot` (offscreen, no scope). `git diff --stat`: `interface.py` and `simulated.py`
   do not change. Read the event printer of `guilive.py` (lines 109–117): it takes `*a`.
8. Records. Commit the product, then `.llm`. Do not push.

## Acceptance criteria

* [x] With the hook installed, a window whose `_on_frame` raises gives exactly one box
      (`QMessageBox.exec` monkeypatched; the fake `exec` processes events for 0.3 s). The
      later errors are only in the log, the state is Stopped, and the test process survives.
      `report_error()` on a non-GUI thread logs and shows no box (tests).
* [x] `main()` calls `setup_log()` and sets the same hook as `gui_main()`: after
      `main(["--simulated"])` with a FakeWindow and `LOCALAPPDATA` at `tmp_path`,
      `sys.excepthook` is the launcher hook and `launcher.log` has a handler on
      `tmp_path/hantek6254/hantek6254.log` (test).
* [x] `opened` (INFO), `closed` and `failed` (WARNING) go to the log. 10 identical `failed`
      messages and then an `opened` give at most 2 log lines for that message, one with the
      repeat count (caplog test).
* [x] `message_label.text()` and its tooltip hold the full text, and the label paints it
      elided. A 300-character message does not raise `window.minimumSizeHint().width()`
      (test).
* [x] After `closed`, `fps_label` and `trigger_label` are empty (extended
      `test_open_error_shows_and_disables_buttons`).
* [x] `opened` carries a calibration status read with `getattr` from `zero_trim`,
      `gain_match` and `volts_cal`. `cal_label` shows `Cal: zero gain volts`, with `-` for
      each one not in use, and a tooltip with the paths. Tests: `SimulatedScope` gives
      `Cal: - - -`; a fake device with a volts-cal file of its id gives `volts`, with no
      file `-`. `interface.py` and `simulated.py` do not change.
* [x] `guishot` (offscreen, no scope) still PASS.
* [x] Verification passes: pytest count and time, I-03, I-01.

## New corrections

* None.

## Run log

* **2026-12-03, run 1 (steps 1–8):** Gate: stage 160 COMPLETE. Baseline 398 passed in
  9.31 s. `launcher.py`: `install_hook(path)` (stderr when there is one, log, box; the hook
  has `launcher_log`), `report_error()` with a `_box_open` guard, the GUI thread check, and
  `on_error` before the box (its exception is logged). `app.py`: `main()` calls
  `setup_log()` and `install_hook()` just before the `QApplication` (the CLI commands come
  first and do not set them), sets `on_error = window.request_stop.emit`, and resets it after
  `exec()`; `gui_main()` uses `install_hook()`; the stage 160 file error handling stays.
  `worker.py`: `CalStatus`, `cal_status()`, `opened(float, object)`. `window.py`:
  `ElidedLabel`, `cal_label`, `cal_text()`, `cal_tooltip()`, `_log()` with the repeat count
  (written at the next different line and in `closeEvent`), the three labels cleared in
  `_on_closed()`. Tests: +5 `test_gui.py` (an `app_env` fixture for `app.main()`; the two
  `FakeWindow` classes get `request_stop`), +5 `test_launcher.py`, 2 tests extended (AC5).
  Final: 408 passed in 10.14 s; I-03 408 passed; I-01 no match; `guishot` PASS 28.5 frames/s,
  `Cal: - - -` in the picture. `interface.py`, `simulated.py`, instruments: no change. The
  `guilive --events` printer takes `*a`: no change needed.
* **Deviations:**
  1. AC2 is in `test_launcher.py` (`test_main_sets_up_the_log_and_the_hook`), not in the
     changed `test_app_opens_record_argument`.
  2. `main()` writes no "Start" line (`gui_main()` writes it; two lines for the shortcut
     otherwise).
  3. Records also: `testing.md` §20 rows, the measurements shard, `readme.md`.
* **Left:** none.

## Mandatory actions for the next run

* None. The stage is COMPLETE. Open questions: the Retry button of stage 160 and print-only for the console entry: no user answer yet.

## Optional fixes

* The device id in the window title (`app.py` passes `device_name="USB"`).

## Open questions

* The console entry now shows the same error box as the shortcut, and it also prints the
  traceback. If the user wants print only, change the hook in `main()`.
