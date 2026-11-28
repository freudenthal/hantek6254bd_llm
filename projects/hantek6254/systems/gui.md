# hantek6254 — system: GUI

**Updated:** 2026-11-28 (stage 070)
**Cap:** 40 KB.

## Files

* `hantek6254/src/hantek6254/gui/worker.py` — `AcquisitionWorker`, states `STOPPED`,
  `RUNNING`, `SINGLE`.
* `hantek6254/src/hantek6254/gui/window.py` — `MainWindow`, `DEFAULT_SETTINGS`,
  `DEFAULT_TRIGGER`, `CHANNEL_COLORS`, `format_volts()`, `format_rate()`.
* `hantek6254/src/hantek6254/gui/app.py` — `main(argv)`. Script entry `hantek6254` in
  `pyproject.toml`.
* `hantek6254/tests/test_gui.py` — offscreen GUI tests.
* `hantek6254/README.md` — end-user documentation.
* `.llm/instruments/guishot/guishot.py` — offscreen render and frame rate check.

## Responsibility

Show the 4 channels and give Run, Stop, and Single. All device I/O is in the worker thread
(I-04). Stage 070: simulated device only, fixed settings. Stage 080 adds the real scope and
the controls.

## Threads and signals

* `MainWindow` makes a `QThread` and an `AcquisitionWorker` (no parent), and moves the worker
  to the thread. `thread.started` → `worker.open_device`.
* GUI → worker, queued: `request_run` → `run`, `request_single` → `single`, `request_stop` →
  `stop`. Shut-down: `QMetaObject.invokeMethod(worker, "shutdown",
  BlockingQueuedConnection)`, then `thread.quit()` and `thread.wait(3000)`. `closeEvent` calls
  `shutdown()`.
* Worker → GUI: `opened(rate)`, `frame_ready(Waveform)`, `state_changed(str)`, `failed(str)`.
* The worker makes its `QTimer` in `open_device()`, so the timer belongs to the worker thread.
  The timer fires every 5 ms. A tick arms the device if it is not armed (not earlier than
  1/30 s after the last frame), then polls. A frame is decoded in the worker and sent. Single
  stops after one frame. Any exception emits `failed("<type>: <text>")` and stops.

## Inputs and outputs

* `MainWindow(device_factory=SimulatedScope, settings=DEFAULT_SETTINGS,
  trigger=DEFAULT_TRIGGER, probes=(1, 1, 1, 1), device_name="Simulated device")`. The factory
  is called in the worker thread.
* Defaults: CH1–CH4, 1 V/div, DC, 1 MSa/s, depth 4096, rising trigger on CH1 at code 153
  (1 V), auto.
* Plot: y in divisions, fixed ±5; x in seconds (time 0 = trigger point), set from each frame.
  Y-axis mouse zoom is off. Legend `CHn <V>/div`. Colours CH1 yellow, CH2 cyan, CH3 magenta,
  CH4 green.
* Buttons: before `opened`, all off. Stopped: Run and Single on. Running or Single: Stop on.
* Status bar: state ("Opening device", "Stopped", "Running", "Single", "No device"), sample
  rate, frame count, frames per second, `Error: ...`.
* `main(argv)`: `--simulated` (default and only device). Returns the `app.exec()` code.

## Notes

* Offscreen rendering on Windows needs `QT_QPA_FONTDIR=C:/Windows/Fonts`, or the text shows as
  boxes. The tests do not check text rendering, so they do not set it.
* Measured frame rate with the simulator: about 21.5 frames/s (30/s cap, 5 ms timer, Windows
  timer resolution).

## Depends on

* `hantek6254.acquisition` (`systems/acquisition.md`): `decode()`, `ScopeDevice`,
  `SimulatedScope`.
* PyQt6 6.12.1 (Qt 6.12.0), pyqtgraph 0.14.0.
