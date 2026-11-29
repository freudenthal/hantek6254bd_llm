# Stage 080 — GUI live acquisition

**Status:** COMPLETE
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `projects/hantek6254/systems/gui.md` — all.
* `projects/hantek6254/systems/device.md` — Inputs and outputs, Behaviour on the scope.
* `projects/hantek6254/invariants.md` — I-03, I-04.
* `projects/hantek6254/backlog.md` — row 080.

## Objective

Use the real scope in the window. Add controls for each channel (on/off, volts per division,
coupling, probe), the timebase, and the trigger (source, edge, level, mode). Handle a scope that
is not connected, and a scope that is disconnected during a capture.

## Not in this stage

* No measurements, cursors, export, or replay (stage 090).
* No record depth control. The depth stays 4096. No trigger position control (the trigger is
  at the centre). No vertical position control.
* No gain or offset correction (stage 100). No packaging and no console-less start (stage 110).

## Deliverables

Product files:

* `src/hantek6254/gui/controls.py` — `ControlPanel` widget, `TIMEBASES`, `timebase_rate()`,
  `trigger_code()`, label helpers.
* `src/hantek6254/gui/worker.py` — `configure` slot, reconnect, error classes, frame rate fix.
* `src/hantek6254/gui/window.py` — control panel, trigger level line, division ticks.
* `src/hantek6254/gui/app.py` — real scope by default, `--simulated`.
* `README.md` — controls, device connection, `--simulated`.
* `tests/test_gui.py`, `tests/test_controls.py`.

`.llm` files: `instruments/guilive/guilive.py`, `systems/gui.md`, `testing.md`,
`measurements.md`, `specifications.md`, `backlog.md`, `todo.md`, this file.

## Initial plan

1. Timebase: `TIMEBASES` 1-2-5 from 5 ns/div to 100 ms/div. The screen has 10 divisions.
   `timebase_rate(tdiv, lanes, depth)` gives the highest rate that the scope can make that is
   not more than `depth / (10 * tdiv)`, or the maximum rate. Thus the record fills the screen
   if the rate permits. Default 0.5 ms/div. The x axis is fixed at ±5 divisions, with a tick
   at each division.
2. Trigger level in volts at the probe tip. `trigger_code(volts, vdiv, probe)` clamps to
   0–255. A dashed horizontal line on the plot shows the level in the colour of the source.
   The user can drag the line or use a spin box.
3. `ControlPanel`: one row for each channel (on/off, V/div at the probe tip, DC/AC, ×1/×10),
   time/div, trigger source (enabled channels only), edge, level, Auto/Normal. It emits
   `changed(Settings, Trigger, probes)`. It does not let the user turn off the last channel.
   If the trigger source is turned off, the source moves to the first enabled channel.
4. Worker: `configure(settings, trigger, probes)` slot. It applies the settings if the device
   is open and re-arms. `frame_ready` also sends the volts per division of the frame, so a
   frame that was in the queue during a change is scaled correctly.
5. Worker errors: `CaptureError` → `failed` message, re-arm, continue. Other `TransportError`
   (disconnect) → close the device, stop, emit `closed(message)`, and try to open again every
   2 s. A failed open also starts the retry. Other exceptions → `failed`, stop. In Auto mode,
   no frame in 2 s + 3 × record time → `CaptureError`.
6. Frame rate fix (stage 070 optional fix): `PreciseTimer`, and arm at once after a frame. The
   30 frames/s cap applies to the poll.
7. `app.main`: the real `Scope` by default, `--simulated` for the simulator. The window title
   names the device.
8. Tests (offscreen, simulated device): control changes reach the worker; a V/div change
   rescales the trace; channel off hides the curve; trigger source follows the channels;
   timebase and trigger code functions; a `CaptureError` in Run does not stop Run; a transport
   error gives "No device", then the retry opens the device again; an open error retries.
9. `guilive.py` (real scope, offscreen): Single at defaults (CH1 0 to 2 div), 0.5 V/div
   (0 to 4 div), 0.2 ms/div (1000 Hz from the edges), falling edge, Normal mode with the level
   above the signal (no frame), Run frame rate. With `--replug`: wait for "No device", then for
   the device again, then Single.
10. README, docs, verification command, I-03 check, I-01 grep.

## Acceptance criteria

* [x] `uv run hantek6254` uses the real scope. `--simulated` uses the simulator.
* [x] V/div, coupling, probe, channel on/off, time/div, and trigger controls change the
      capture (unit tests and `guilive` on the scope).
* [x] The trigger level line shows the level and the user can drag it (unit test).
* [x] No scope at start: "No device", then the window connects when the scope is connected
      (unit test).
* [x] Disconnect during Run: "No device", no crash, and reconnect after the scope is connected
      again (unit test; `guilive --replug` on the scope).
* [x] All device calls stay in the worker thread (I-04, unit test).
* [x] Run frame rate on the simulator is 25 frames/s or more.
* [x] Verification command passes without a scope (I-03). Docs updated. Both commits start with
      `stage-080:`.

## New corrections

## Run log

### 2026-11-28 — run 1

* Wrote this stage file from `backlog.md` 080 and `templates/plan.md`. Baseline: 107 passed in
  2.81 s. `voltcheck` PASS (CH1 and CH2 on the compensation output).
* Steps 1–5, 7, 8 as planned. Test expectation error: 1 ms/div gives divider 306 (305.2 rounded
  up), not 305. Render check: removed the pyqtgraph SI prefix "(x0.001)" from the time axis and
  labelled every division.
* Step 6 deviation: `PreciseTimer` and arm-at-once did not change 21.5 frames/s. Cause:
  `time.monotonic` on Windows has 15.6 ms resolution. The worker now uses `time.perf_counter`:
  28.5 frames/s (simulator). On the scope 22 frames/s: the scope reports ready only at the third
  status poll after arm. Deviation: the worker polls during the frame interval and keeps the
  frame in `_pending` until the interval ends: 27–28 frames/s on the scope.
* Step 9: `guilive` steps 1–7 PASS. First `--replug` run FAIL: no "No device"; last message
  "CaptureError: No frame in 2.0 s"; Single after the replug gave no frame. Not reproduced: a
  Scope-only script showed DeviceNotFound (errno 19, −4) and a clean reopen, and a second
  `guilive --replug --events` run PASS (No device at once, reconnect, Single). Deviation:
  `guilive` starts Run before the unplug (a disconnect is found only by a transfer) and has
  `--events`.
* Step 10: 126 passed in 2.58 s (3 runs equal). I-03: 126 passed with `usb.core.find` patched to
  raise. I-01 grep: no match. README updated.
* Exit: product `6974d8b`. Docs: `systems.md`, `systems/gui.md` (rewritten), `testing.md`,
  `measurements.md`, `specifications.md` §20, §30, `backlog.md` (080 removed; depth, trigger
  position, vertical position moved to 090), `todo.md`, root `readme.md`.

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

* When Stopped, a disconnect shows only at the next Run or Single. A slow status poll (1 s)
  when Stopped would show it at once.
* After a reconnect the state is Stopped. It could go back to Running if it was running.
* In Normal mode, a capture that ends with no edge gives a `CaptureError` message on each frame
  time. Not seen on the scope: in stage 080 Normal mode gave no frame and no message.

## Open questions

* First `guilive --replug` run failed ("No frame in 2.0 s", no "No device", no frame after the
  replug). The next two runs were clean. Cause not known. Watch for it in stage 100.
* Why does the scope report ready only at the third status poll after arm? Is the status reply
  late by two requests?
