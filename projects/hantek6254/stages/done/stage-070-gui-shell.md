# Stage 070 — GUI shell

**Status:** COMPLETE
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `projects/hantek6254/specifications.md` — §10, §20, §30.
* `projects/hantek6254/invariants.md` — I-03, I-04.
* `projects/hantek6254/systems/acquisition.md` — all.
* `projects/hantek6254/backlog.md` — rows 070 and 080.

## Objective

Add the first PyQt6 window: a pyqtgraph plot of 4 channels with Run, Stop, and Single, on the
simulated device. Set the run command. Write the end-user `README.md`.

## Not in this stage

* No real scope in the GUI (stage 080). The device is `SimulatedScope` only.
* No controls for volts per division, timebase, or trigger (stage 080). The settings are fixed.
* No measurements, cursors, export, or replay (stage 090). No packaging (stage 110).

Deviation from the backlog, decided when this file was written: the worker thread moves from
stage 080 to this stage. Stage 080 would otherwise rewrite the acquisition loop. The worker is
device-neutral, so stage 080 only gives it a `Scope`.

## Deliverables

Product files:

* `src/hantek6254/gui/__init__.py`
* `src/hantek6254/gui/worker.py` — `AcquisitionWorker` (QObject in a QThread). It owns the
  device. It opens, applies settings, arms, polls, decodes, and closes in its own thread.
* `src/hantek6254/gui/window.py` — `MainWindow`: plot, Run, Stop, Single, status bar.
* `src/hantek6254/gui/app.py` — `main(argv)`.
* `pyproject.toml` — script entry `hantek6254 = "hantek6254.gui.app:main"`.
* `README.md` — end-user documentation.
* `tests/test_gui.py` — offscreen GUI tests.

`.llm` files: `instruments/guishot/guishot.py`, `systems.md`, `systems/gui.md`, `testing.md`,
`measurements.md`, `specifications.md`, `backlog.md`, `todo.md`, this file.

## Initial plan

1. `AcquisitionWorker(device_factory, settings, trigger, probes)`. Signals: `opened`,
   `frame_ready(Waveform)`, `state_changed(str)` ("Stopped", "Running", "Single"), `failed(str)`.
   Slots: `open_device()`, `run()`, `single()`, `stop()`, `shutdown()`. A QTimer in the worker
   thread polls every 5 ms. Frames are limited to 30 per second (the simulator returns at
   once). `Single` stops after one frame. A device error emits `failed` and stops.
2. `MainWindow(device_factory=SimulatedScope)`: makes the QThread and the worker, and talks to
   the worker only through queued signals (I-04). Plot: y in divisions (±5), x in seconds,
   4 curves with fixed colours, a legend with the volts per division, grid. Buttons Run, Stop,
   Single, enabled by state. Status bar: state, sample rate, frame count, frames per second,
   and errors. Close: stop and quit the thread before the window closes.
3. Fixed settings: CH1–CH4, 1 V/div, DC, 1 MSa/s, depth 4096, rising trigger on CH1 at 1 V,
   auto. Probe ×1.
4. `app.main(argv)`: `--simulated` (default, the only device in this stage). Run command:
   `uv run hantek6254`.
5. Tests with `QT_QPA_PLATFORM=offscreen`, no new dependency: the window starts with the
   simulated device; Single gives one frame and stops; Run gives frames until Stop; every
   device call runs outside the GUI thread (a wrapper records the thread); a device error shows
   in the status bar; close ends the thread.
6. `guishot.py`: render the window offscreen after a Single, save a PNG to scratch, and look
   at it. Measure the frame rate in Run for 2 s.
7. `README.md`: what the product is, needs (Windows 11, WinUSB through Zadig), install with uv,
   run command, current state, license. ASD-STE100.
8. Run the verification command, the I-03 check, and the I-01 grep. Record count and runtime.

## Acceptance criteria

* [x] `uv run hantek6254` opens the window with the simulated device.
* [x] Run, Stop, and Single work, and the buttons follow the state (unit tests).
* [x] All device calls run in the worker thread (I-04, unit test).
* [x] A device error shows in the status bar and stops acquisition (unit test).
* [x] Closing the window stops the worker thread (unit test).
* [x] The rendered window shows 4 channel traces with the expected shapes (guishot PNG).
* [x] `README.md` is written. The verification command passes without a scope (I-03). I-01
      grep has no match.
* [x] Docs are updated. Both commits start with `stage-070:`.

## New corrections

## Run log

### 2026-11-28 — run 1

* Wrote this stage file from `backlog.md` 070 and `templates/plan.md`. Baseline: 100 passed in
  0.67 s.
* Steps 1–5 as planned. Shut-down uses a blocking queued call of `worker.shutdown`, then
  `thread.quit()` and `wait()`. 7 GUI tests pass, 5 runs equal (about 1.05 s), no warnings.
* Step 6: `guishot` PASS. First PNG had boxes for all text: the offscreen platform finds no
  fonts on Windows. Deviation: guishot sets `QT_QPA_FONTDIR=C:/Windows/Fonts`. The PNG shows 4
  traces with the expected shapes, the legend, the buttons, and the status bar. Status labels
  ran together: added padding. Frame rate 21.5 frames/s. `uv run hantek6254` offscreen: still
  running after 3 s.
* Step 7: `README.md` written. Also added `readme = "README.md"` to `pyproject.toml`.
* Step 8: 107 passed in 1.29 s. I-03: 107 passed with `usb.core.find` patched to raise. I-01
  grep: no match.
* Exit: product `161d365`. Docs updated: `systems.md`, new `systems/gui.md`, `testing.md`,
  `measurements.md`, `specifications.md` §20 (run command), §30, `backlog.md` (080 text: the
  worker exists), `todo.md`, root `readme.md`.

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

* The frame rate is 21.5/s, not 30/s, because arm waits for the next 5 ms tick after the 33 ms
  gap and Windows timers are coarse. Stage 080 can arm at once when the gap ends.
* The app is a console script, so a console window opens with it. Stage 110 can use a GUI
  script entry or a launcher.

## Open questions

* The user has not seen the window on the real desktop yet. Only offscreen renders are checked.
