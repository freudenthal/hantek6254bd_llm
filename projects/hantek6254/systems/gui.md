# hantek6254 — system: GUI

**Updated:** 2026-12-03 (stage 210)
**Cap:** 40 KB.

## Files

* `hantek6254/src/hantek6254/gui/worker.py` — `AcquisitionWorker`, states `STOPPED`,
  `RUNNING`, `SINGLE`, `AUTO_TIMEOUT_S`, `describe()`, `CalStatus`, `cal_status()` (stage
  170).
* `hantek6254/src/hantek6254/gui/controls.py` — `ControlPanel`, `TIMEBASES`, `timebase_rate()`,
  `trigger_code()`, `DEPTH`, `PROBES` (1, 10, 100), `POSITION_LIMIT`, `DIVISIONS_X`,
  `DIVISIONS_Y`, `CHANNEL_COLORS`, `format_volts()`, `format_rate()`, `format_seconds()`,
  `format_si()`.
* `hantek6254/src/hantek6254/gui/view.py` (stage 115) — `window_range()`, `view_limits()`,
  `zoom_factor()`, `is_window()`, `tick_step()`, `format_tick()`, `view_ticks()`,
  `axis_label()`, `MIN_SAMPLES` (20).
* `hantek6254/src/hantek6254/gui/generator_panel.py` (stage 125) — `GeneratorPanel`,
  `FrequencyBox`, `parse_frequency()`, `format_frequency()`, `step_125()`, `WAVE_NAMES`,
  `FREQUENCY_MIN` (0.001 Hz), `DEFAULT`.
* `hantek6254/src/hantek6254/gui/cursors.py` — `Cursors` (group box and plot lines), modes
  `OFF`, `TIME`, `VOLTAGE`.
* `hantek6254/src/hantek6254/gui/window.py` — `MainWindow`, `Capture`, `DEFAULT_SETTINGS`,
  `DEFAULT_TRIGGER`, `DEFAULT_LEVEL`, `COLUMNS`, `MEASURE_INTERVAL_S`.
* `hantek6254/src/hantek6254/gui/app.py` — `main(argv)`. Script entry `hantek6254` in
  `pyproject.toml`. Stage 110: `gui_main(argv)` (GUI entry `hantek6254-gui`, no console),
  `shortcut_command()`. `scope_factory()` (stage 135), `zero_calibration()` (stage 105),
  `gain_calibration()` (stage 106).
* `hantek6254/src/hantek6254/gui/state.py` (stage 180) — `WindowState`, `STATE_VERSION`,
  `GENERATOR_KEYS`, `default_state_path()`, `load()`, `save()`.
* `hantek6254/src/hantek6254/gui/launcher.py` (stage 110) — `draw_icon()`, `app_icon()`,
  `write_icon()`, `setup_log()`, `report_error()`, `set_app_id()`, `install_shortcuts()`,
  `remove_shortcuts()`, `gui_executable()`.
* `hantek6254/tests/test_gui.py`, `hantek6254/tests/test_controls.py`,
  `hantek6254/tests/test_launcher.py`, `hantek6254/tests/test_zoom.py`,
  `hantek6254/tests/test_generator_panel.py`, `hantek6254/tests/test_state.py`.
* `hantek6254/README.md` — end-user documentation.
* `.llm/instruments/guishot/guishot.py` — offscreen render and frame rate, simulated device.
* `.llm/instruments/guilive/guilive.py` — offscreen window checks on the real scope.
* `.llm/instruments/genpanel/genpanel.py` — generator panel on the real scope (stage 125).

## Responsibility

Show the 4 channels, Run, Stop, Single, the controls, the measurement table, and the cursors.
Save, open (replay), and export records. All device I/O is in the worker thread (I-04). Find a
missing or lost scope and connect again.

## Threads and signals

* `MainWindow` makes a `QThread` and an `AcquisitionWorker` (no parent), and moves the worker
  to the thread. `thread.started` → `worker.open_device`.
* GUI → worker, queued: `request_run` → `run`, `request_single` → `single`, `request_stop` →
  `stop`, `request_configure(Settings, Trigger, probes)` → `configure`,
  `request_generator(GeneratorSettings)` → `set_generator` (stage 125). Shut-down:
  `QMetaObject.invokeMethod(worker, "shutdown", BlockingQueuedConnection)`, then
  `thread.quit()` and `thread.wait(3000)`. `closeEvent` calls `shutdown()`.
* Worker → GUI: `opened(rate, cal)` (stage 170: `cal` is a `CalStatus` that
  `cal_status(device)` reads with `getattr` after the open), `closed(message)`,
  `configured(rate)`,
  `frame_ready(Frame, Waveform, probes)`, `state_changed(str)`, `failed(str)`.
* The worker makes its timers in the first `open_device()`, so they belong to the worker
  thread. Poll timer: 5 ms, `PreciseTimer`. Retry timer: single shot, `retry_ms` (2000).
* Tick: if no frame is pending, arm (if not armed) and poll. A ready frame is decoded and kept
  in `_pending`, and the next capture is armed at once (not in Single). The pending frame is
  sent when 1/30 s has passed since the last frame. Single stops after one frame.
* First frame (stage 200, G-18 closed): `open_device()` sets `_drop_first` before `opened`;
  `_tick()` drops the first frame after each open (start and reconnect) and arms again. On
  the scope that frame read 10–16 % more Vpp than frame 2 (`capturecheck --first`). The
  open does not capture (a Normal trigger with no edge would make the open fail).
* Errors: `CaptureError` → `failed`, arm again, continue. Other `TransportError` → stop, close
  the device, `closed(message)`, start the retry timer. A `TransportError` at open does the
  same. Any other exception at open (for example `CalibrationFileError`, a damaged
  calibration file) is permanent (stage 160): stop, close, `closed(message)`, then
  `failed(message)` (for a damaged file + "Delete the file or make it again: <path>");
  no retry; the window shows "No device", buttons off, "Error: ...". The user fixes the file
  and starts the application again. Any other exception after open → `failed`, stop. In Auto mode, no frame in `AUTO_TIMEOUT_S` (2 s) + 3 × record
  time → `CaptureError`.
* After a reconnect the state is Stopped. The settings stay.
* Generator (stage 125): `AcquisitionWorker(generator=...)` keeps the panel settings. Each
  `open_device()` (start and reconnect) sends them after `apply()`, so the panel default
  (off) switches off an output that an earlier session left on. `set_generator()` with no
  device only keeps the settings; with a device it sends them (errors → `_handle()`) and
  arms again at the next tick (as `configure`). `shutdown()` sends the settings with
  `enabled=False` before the close, if the output is on (errors ignored).

## Inputs and outputs

* `MainWindow(device_factory=SimulatedScope, settings=DEFAULT_SETTINGS,
  trigger=DEFAULT_TRIGGER, probes=(1, 1, 1, 1), device_name="Simulated device",
  timebase=0.5e-3, level=1.0, retry_ms=2000, state_path=None)`. With no `state_path` no
  state file is read or written (simulated device, instruments, tests). The factory is called in the worker thread. The
  control panel computes the rate; `settings.rate` is not used.
* Defaults: CH1–CH4, 1 V/div, DC, ×1, position 0, 0.5 ms/div (816.99 kSa/s), depth 4096,
  horizontal position 0, rising trigger on CH1 at 1 V, Auto.
* `ControlPanel.changed(Settings, Trigger, probes)` after each user change that changes the
  settings. `view_changed()` after a vertical position change (view only, no configure).
  V/div lists show `RANGES × probe`. The last channel cannot be turned off. If the trigger
  source is turned off, the source moves to the first enabled channel. A probe change on the
  source channel scales the level. The level is clamped to ±5 divisions.
* Depth list: `depths_for(lanes)`. A channel change that makes the depth too large selects the
  largest valid depth. Horizontal position: divisions, ±50, step 0.5; `center_time()` =
  position × time/div. Vertical position: divisions, ±5, step 0.1, for each channel.
* `timebase_rate(tdiv, lanes, depth=4096, position=0)`: the highest rate ≤
  `depth / ((10 + 2 |position|) × tdiv)`, or `max_rate(lanes)`. The record (trigger at the
  centre) covers the screen at any position.
* `set_values(settings, timebase, source, falling, level, probes)`: show a record's settings
  (nearest time/div, position 0), then one `changed`.
* Plot: y in divisions, fixed ±5. Trace y = volts / (V/div now) + vertical position. The last
  capture is drawn again after each control change, so a stopped trace or a replay follows
  V/div and position. x = centre ± 5 div, a labelled tick at each division, no SI prefix.
  Curves: `setDownsampling(auto=True, method="peak")`, `setClipToView(True)`. Dashed line at
  time 0.
* Stage 115, zoom and scroll (view only, nothing goes to the worker): the `ViewBox` mouse is
  on for x, off for y. Wheel = zoom around the pointer, left drag = scroll, right drag = x
  zoom (pyqtgraph defaults). `setLimits`: x inside the union of the time/div window
  (`window_range(center_time, tdiv)`) and `wave.time[0..-1]` of the last capture; smallest
  span 20 sample periods (`wave.rate`, or `settings.rate` before a capture). The limits
  change at each frame, control change, and replay (set only when they differ).
  `_show_settings()` resets the view when the window changes (time/div, horizontal
  position), else it keeps the view. `reset_zoom()`: the button "Reset zoom", a left
  double-click (`scene().sigMouseClicked`), and `open_record()`. `sigXRangeChanged` →
  `_on_view_range()`: ticks and label. At the window: a tick at each division and
  `Time (<tdiv>/div)`. Zoomed: ticks at multiples of `tick_step(span)` (1, 2, 5 × 10^n,
  at most 10 per view), decimals from the step, and `Time (<tdiv>/div, zoom ×F, <step>/tick)`. Level line = level / scale + position of the source; bounds = the screen part of
  ±5 div around the position.
* Legend `CHn <V>/div` and `+x.x div` if the position is not 0.
* Generator row (stage 125), under the measurement table: `GeneratorPanel(settings=DEFAULT)`,
  a `QWidget` with one `QHBoxLayout`: Wave (Sine, Square, Ramp, DC), Frequency
  (`FrequencyBox`: SI text, `parse_frequency()` reads `2.5k`, `1 MHz`, `250 m`; m = milli,
  M = mega; 0.001 Hz–25 MHz, 3 decimals; `stepBy()` = `step_125()`), Amplitude in Vpp
  (0–7, settings hold Vpp / 2), Offset ("DC level" for DC), Duty % (1–99, Square and Ramp
  only), button "Output off" / "Output on" (green). Frequency and amplitude are off for DC.
  All boxes: no keyboard tracking. `_refresh()` sets the amplitude maximum to
  2 × (3.5 − |offset|) first, then the offset range ±(3.5 − Vpp / 2) (±3.5 for DC), so the
  panel cannot make invalid settings; from DC with a large offset, the amplitude becomes
  smaller. `changed(GeneratorSettings)` only when the settings differ from the last sent.
  Defaults: sine 1 kHz, 2 Vpp, 0 V, 50 %, off. Stage 180: the window of the real scope
  saves the values in `window-state.json` (output always off at start, §180).
* Measurement table under the plot: rows CH1–CH4 (rows of off channels hidden), columns Vpp,
  Max, Min, Mean, RMS, Freq, Period, and "Clipped". `format_si()` with 4 digits. Resolution
  for the frequency: 2 codes. While Running: at most every 0.25 s; at once in Single, at Stop,
  after a control change when not Running, and at replay.
* Cursors group (under the control panel): mode Off / Time / Voltage, channel (Voltage only),
  readout t1, t2, Δt, 1/Δt or V1, V2, ΔV. New lines at ±2 div. `set_view(view, scales,
  offsets)` gets the visible x range (stage 115). The time lines move into the view (centre
  ± 2 view divisions) only when neither line is in it, so a zoom on one line keeps the
  pair. Volt values use the V/div and position of now.
* File menu: Open record (Ctrl+O), Save record (Ctrl+S), Export CSV (Ctrl+E), Quit. Save and
  Export are off until a capture exists. `Capture(wave, record)`: a live frame becomes a
  `Record` with the trigger source, edge, level, and time/div at its arrival. A missing
  extension is added. Errors: status bar `Error: ...` and `QMessageBox.warning`.
* `open_record(path)`: load (error → warning, no change), Stop, `set_values()`, draw, state
  label `Replay: <name>`, rate of the record. Frames that arrive while `replay_name` is set are
  dropped. Run or Single clears it.
* Buttons: no device → all off. Stopped: Run and Single on. Running or Single: Stop on.
* Status bar: state ("Opening device", "Stopped", "Running", "Single", "No device",
  "Replay: ..."), sample rate, "Triggered" / "Not triggered", frame count, frames per second,
  calibration, message. Stage 170: the calibration label is `Cal: zero gain volts`, a word
  is `-` when that file is not in use (the simulated device: `Cal: - - -`); its tooltip
  gives the device id, each file "in use (N entries)", "no file" or "not used (another
  scope or empty)" with the path, and the generator trim. The message is an
  `ElidedLabel`: `text()` and the tooltip hold the full text, the paint is elided, and it
  cannot widen the window. `closed` clears the frames per second, trigger and calibration
  labels. `opened` (INFO), `closed` and `failed` (WARNING) go to the `hantek6254` log; a
  repeated line only counts ("The last message repeated N times."). Both entries
  (`main()`, `gui_main()`) write the log and set `launcher.install_hook()`; one error box
  at a time (`launcher.report_error()`), only on the GUI thread, after `launcher.on_error`
  (Stop).
* `main(argv)`: the real scope from `scope_factory()` (a `Scope` with
  `default_trim_path()`, `default_gain_path()`, `default_volts_path()`; title "Hantek 6254BD
  — USB"), or `--simulated`; optional record path. `--zero-cal` runs `zero_calibration()`
  and `--gain-cal` runs `gain_calibration()`: measure, save, print the result, exit code 1
  for a `TransportError` or `CalibrationFileError`. `WA_DeleteOnClose`. Side panel 380 px. Stage 180: the real scope gets
  `state_path=default_state_path()` (`%LOCALAPPDATA%\hantek6254\window-state.json`):
  the window restores the channels, probes, positions, timebase, depth, trigger,
  generator values, cursor mode, folder and size, and saves them at close (§180). A bad
  file gives the defaults and a WARNING. `--simulated`: no file, 1400 × 760.
* Stage 110: `main()` sets the application icon (`launcher.app_icon()`, a yellow square wave
  on a dark screen, 16–256 px). `--install-shortcut` writes
  `%LOCALAPPDATA%\hantek6254\hantek6254.ico` and makes `Hantek 6254BD.lnk` on the desktop and
  in the Start menu Programs folder (PowerShell `WScript.Shell`; the paths go in environment
  variables) with target `.venv\Scripts\hantek6254-gui.exe` and working folder the user's
  home. `--remove-shortcut` deletes them. `gui_main()` logs start and exit to
  `%LOCALAPPDATA%\hantek6254\hantek6254.log` (256 KB, 1 backup), sets the task bar ID
  `hantek6254.app`, and sends an exception at start or in a Qt slot (`sys.excepthook`) to the
  log and a message box.

## Notes

* Offscreen rendering on Windows needs `QT_QPA_FONTDIR=C:/Windows/Fonts`, or the text shows as
  boxes. The tests do not check text rendering, so they do not set it.
* Use `time.perf_counter` for short intervals. `time.monotonic` on Windows has a resolution of
  about 15.6 ms.
* The scope reports "ready" only at the third status poll after arm (stage 080). Thus the
  worker polls during the frame interval.
* A disconnect is found only by a USB transfer. When Stopped, the window shows "No device" only
  at the next Run or Single.
* With `setClipToView(True)`, `curve.getData()` gives only the visible points. Tests and
  instruments use `curve.getOriginalDataset()`.
* A `MainWindow` deleted by Python garbage collection can print "wrapped C/C++ object of type
  ViewBox has been deleted" (pyqtgraph legend anchor). The test fixture calls `deleteLater()`;
  the app sets `WA_DeleteOnClose`.
* Frame rate at depth 16384 × 4 channels on the scope: 28.5 frames/s (stage 090).
* pyqtgraph drops mouse moves that come faster than `mouseRateLimit` (100/s). Test drags
  send moves at once, so `tests/test_zoom.py` sets the option to -1 and back. A test drag
  is sent to `plot.viewport()` as `QMouseEvent`s; the window must be shown.
* The legend shows an icon for a hidden curve (channel off). Seen in stage 115; older.

## Depends on

* `hantek6254.acquisition` (`systems/acquisition.md`): `decode()`, `volts_to_code()`,
  `ScopeDevice`, `SimulatedScope`.
* `hantek6254.analysis` (`systems/analysis.md`): `measure()`, `Record`, `RecordError`.
* `hantek6254.device` (`systems/device.md`): `Scope`, `Settings`, `Trigger`, `CaptureError`,
  timing functions. `hantek6254.usb.TransportError`.
* PyQt6 6.12.1 (Qt 6.12.0), pyqtgraph 0.14.0.
