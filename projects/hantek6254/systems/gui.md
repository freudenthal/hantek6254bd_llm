# hantek6254 — system: GUI

**Updated:** 2026-11-28 (stage 080)
**Cap:** 40 KB.

## Files

* `hantek6254/src/hantek6254/gui/worker.py` — `AcquisitionWorker`, states `STOPPED`,
  `RUNNING`, `SINGLE`, `AUTO_TIMEOUT_S`, `describe()`.
* `hantek6254/src/hantek6254/gui/controls.py` — `ControlPanel`, `TIMEBASES`, `timebase_rate()`,
  `trigger_code()`, `DEPTH`, `PROBES`, `DIVISIONS_X`, `DIVISIONS_Y`, `CHANNEL_COLORS`,
  `format_volts()`, `format_rate()`, `format_seconds()`.
* `hantek6254/src/hantek6254/gui/window.py` — `MainWindow`, `DEFAULT_SETTINGS`,
  `DEFAULT_TRIGGER`, `DEFAULT_LEVEL`.
* `hantek6254/src/hantek6254/gui/app.py` — `main(argv)`. Script entry `hantek6254` in
  `pyproject.toml`.
* `hantek6254/tests/test_gui.py` — offscreen GUI tests. `hantek6254/tests/test_controls.py` —
  timebase, trigger code, and label functions.
* `hantek6254/README.md` — end-user documentation.
* `.llm/instruments/guishot/guishot.py` — offscreen render and frame rate, simulated device.
* `.llm/instruments/guilive/guilive.py` — offscreen window checks on the real scope.

## Responsibility

Show the 4 channels. Give Run, Stop, Single, and the controls for channels, timebase, and
trigger. All device I/O is in the worker thread (I-04). Find a missing or lost scope and connect
again.

## Threads and signals

* `MainWindow` makes a `QThread` and an `AcquisitionWorker` (no parent), and moves the worker
  to the thread. `thread.started` → `worker.open_device`.
* GUI → worker, queued: `request_run` → `run`, `request_single` → `single`, `request_stop` →
  `stop`, `request_configure(Settings, Trigger, probes)` → `configure`. Shut-down:
  `QMetaObject.invokeMethod(worker, "shutdown", BlockingQueuedConnection)`, then
  `thread.quit()` and `thread.wait(3000)`. `closeEvent` calls `shutdown()`.
* Worker → GUI: `opened(rate)`, `closed(message)`, `configured(rate)`,
  `frame_ready(Waveform, scales)`, `state_changed(str)`, `failed(str)`. `scales` is the volts
  per division at the probe tip of the frame's own settings, so a frame from before a change is
  drawn correctly.
* The worker makes its timers in the first `open_device()`, so they belong to the worker
  thread. Poll timer: 5 ms, `PreciseTimer`. Retry timer: single shot, `retry_ms` (2000).
* Tick: if no frame is pending, arm (if not armed) and poll. A ready frame is decoded and kept
  in `_pending`, and the next capture is armed at once (not in Single). The pending frame is
  sent when 1/30 s has passed since the last frame. Single stops after one frame.
* Errors: `CaptureError` → `failed`, arm again, continue. Other `TransportError` → stop, close
  the device, `closed(message)`, start the retry timer. A failed open does the same. Any other
  exception → `failed`, stop. In Auto mode, no frame in `AUTO_TIMEOUT_S` (2 s) + 3 × record
  time → `CaptureError`.
* After a reconnect the state is Stopped. The settings stay.

## Inputs and outputs

* `MainWindow(device_factory=SimulatedScope, settings=DEFAULT_SETTINGS,
  trigger=DEFAULT_TRIGGER, probes=(1, 1, 1, 1), device_name="Simulated device",
  timebase=0.5e-3, level=1.0, retry_ms=2000)`. The factory is called in the worker thread. The
  control panel computes the rate from the timebase; `settings.rate` is not used.
* Defaults: CH1–CH4, 1 V/div, DC, ×1, 0.5 ms/div (816.99 kSa/s), depth 4096, rising trigger on
  CH1 at 1 V, Auto.
* `ControlPanel.changed(Settings, Trigger, probes)` after each user change. V/div lists show
  `RANGES × probe`. The last channel cannot be turned off. If the trigger source is turned off,
  the source moves to the first enabled channel. A probe change on the source channel scales
  the level, so the level stays at the same place on the screen. The level is clamped to ±5
  divisions.
* `timebase_rate(tdiv, lanes, depth=4096)`: the highest rate ≤ `depth / (10 × tdiv)`, or
  `max_rate(lanes)`. `TIMEBASES`: 1-2-5 from 5 ns to 100 ms per division.
* `trigger_code(volts, vdiv, probe)`: `volts_to_code()` clamped to 0–255.
* Plot: y in divisions, fixed ±5, a tick at each division. x fixed at ±5 divisions of the
  timebase, a labelled tick at each division, no SI prefix. Mouse pan, zoom, menu, and the
  auto-range button are off. Dashed vertical line at time 0. Dashed horizontal level line in the
  source colour, movable, bounds ±5 div; `sigPositionChangeFinished` sets the level.
* Legend `CHn <V>/div` (empty text for an off channel). Colours CH1 yellow, CH2 cyan, CH3
  magenta, CH4 green.
* Buttons: no device → all off. Stopped: Run and Single on. Running or Single: Stop on.
* Status bar: state ("Opening device", "Stopped", "Running", "Single", "No device"), sample
  rate, "Triggered" / "Not triggered", frame count, frames per second, message (`Error: ...`,
  or `<closed message> Trying again.`).
* `main(argv)`: the real `Scope` (title "Hantek 6254BD — USB"), or `--simulated`. Window
  1300 × 700. Returns the `app.exec()` code.

## Notes

* Offscreen rendering on Windows needs `QT_QPA_FONTDIR=C:/Windows/Fonts`, or the text shows as
  boxes. The tests do not check text rendering, so they do not set it.
* Use `time.perf_counter` for short intervals. `time.monotonic` on Windows has a resolution of
  about 15.6 ms. It limited the stage 070 frame rate to 21.5 frames/s.
* The scope reports "ready" only at the third status poll after arm (stage 080, 2 polls without
  a frame before every frame). Thus the worker polls during the frame interval.
* A disconnect is found only by a USB transfer. When Stopped, the worker does no transfer, so
  the window shows "No device" only at the next Run or Single.

## Depends on

* `hantek6254.acquisition` (`systems/acquisition.md`): `decode()`, `volts_to_code()`,
  `ScopeDevice`, `SimulatedScope`.
* `hantek6254.device` (`systems/device.md`): `Scope`, `Settings`, `Trigger`, `CaptureError`,
  timing functions. `hantek6254.usb.TransportError`.
* PyQt6 6.12.1 (Qt 6.12.0), pyqtgraph 0.14.0.
