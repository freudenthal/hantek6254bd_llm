# hantek6254 — testing

**Role:** how the project is verified. Check registry and instruments.
**Cap:** 40 KB.
**Updated:** 2026-12-03 (stage 150)

## 10. Verification method

The verification command is `uv run pytest -q`, run in `hantek6254\`. It runs the unit tests. Unit tests need no hardware
(invariant I-03).

A hardware check needs the scope on a USB 2.0 high-speed port. A hardware check is manual. It is
not part of the verification command. Record each hardware check result in `measurements.md`.

## 20. Check registry

| Check | What it proves | Where it runs |
|---|---|---|
| `tests/test_smoke.py::test_version` | The package imports and has version 0.1.0. | Verification command |
| `tests/test_smoke.py::test_libusb_backend_loads` | pyusb imports and `libusb-1.0.dll` from `libusb_package` loads. | Verification command |
| `tests/test_smoke.py::test_gui_libraries_import` | PyQt6 and pyqtgraph import. | Verification command |
| `tests/test_transport.py::test_startup_order_matches_reference` | The start-up transfers and SPI delays match references/hantek6254bd-mac.md §30, in order. | Verification command |
| `tests/test_transport.py` (error tests) | Missing device → `DeviceNotFound`; claim failure or libusb `-3`/`-6`/`-12` → `DeviceAccessError`; ping byte 0 ≠ 1 → `LinkSpeedError`; disconnect `-4` → `DeviceNotFound`; other → `TransportError`. The transport is closed after a failed open. | Verification command |
| `tests/test_transport.py` (other tests) | Find by VID/PID with the given backend, configuration only when not 1, context manager, kept replies, calibration read of 1154 bytes, short reply error. 21 tests in the file. | Verification command |
| `tests/test_timing.py` | Lane count, depth limits, `sampling_clock()` (divider 2 = divide by 2.5, multiplier above 125 MSa/s, rejects), `max_rate()`, `capture_window()`. 20 tests. | Verification command |
| `tests/test_calibration.py` | Table parse and round trip, bad signature and size, midpoint blocks and pairs, bad arguments, `missing()`, `uniform()`; zero trim and gain match files. Stage 150, for the 3 per-unit files: a failed save (`os.replace` raises) keeps the old file and leaves no temporary file; save replaces; `[]`, `null`, `"x"`, `7` raise `CalibrationFileError` with `path`; a missing file or another device gives an empty object; a channel of 1.0, true, −1, 4 or text is refused; zero trim step limit ±0x4000. 84 tests. | Verification command |
| `tests/test_decode.py` | Codes to volts and back by hand, probe factor, time axis with and without trigger, `decode()` per channel range, clipped flag. 5 tests. | Verification command |
| `tests/test_simulated.py` | `Scope` and `SimulatedScope` meet `ScopeDevice` with the same method parameters. Simulator: same settings rules and rate, open/apply/arm order, frame shape in 1–4 channel modes, trigger index on the edge (rising, falling), default signals decode to their volts and 1 kHz, auto without edge, normal timeout, AC coupling, clipping, same seed gives same frames. 15 tests. | Verification command |
| `tests/test_gui.py` | Offscreen (`QT_QPA_PLATFORM=offscreen`). The window starts with the simulated device (I-04 check); Single gives one frame and stops (CH1 trace 0 to 2 div); Run gives frames until Stop; buttons follow the state; every device call runs outside the GUI thread (I-04); a `CaptureError` shows and Run continues; another exception shows and stops; an open error shows "No device" and disables the buttons; no device at start, then connect; disconnect during Run, then reconnect; a `TransportError` closes and opens again; V/div rescales the trace; probe ×10; channel off hides the curve and moves the trigger source; the last channel stays on; timebase sets rate and x range; trigger controls reach the worker; level line drag; Run frame rate 25–31/s; close ends the thread and closes the device. Stage 090: measurement table values and hidden rows; Clipped; time and voltage cursors; vertical position moves trace and level line; stopped trace follows V/div; horizontal position and depth 16384; save, export, open (replay), no live frame in replay, Run back to live; bad record warning; app record argument. 28 tests. | Verification command |
| `tests/test_launcher.py` | Stage 110. Icon at all sizes and the `.ico` file; log set-up (one handler) and the error box; `gui_main()` with an error at start, in a slot, and a normal exit; shortcut install and remove with the PowerShell call replaced (paths in the environment, missing `hantek6254-gui.exe`, PowerShell error); `--install-shortcut` and `--remove-shortcut` options. 9 tests. | Verification command |
| `tests/test_zoom.py` | Stage 115. `view.py`: window, limits (record, smallest span), zoom factor, tick step, tick labels and decimals, axis label. Window (shown offscreen, CH1, 50 ns/div, depth 65536): wheel zoom around the pointer, y fixed, full record, 20-sample limit; drag scroll and stop at the record end; a cursor and the level line drag move the line, not the view; reset by double-click, button, time/div, position; zoom stays at a V/div change and in Run; ticks follow, a cursor pair stays; replay resets. 9 tests. | Verification command |
| `tests/test_generator.py` | Stage 120. `dds_scale()` (real `0x15E0` bytes, limits), frequency, amplitude, and offset words; cmd `0x35` as SDK sample 1; DC has no amplitude; wave tables (sine, square 0.3, ramp, DC); download blocks (`0x33`, 16 × 250 + 96, int16); on/off and control bytes; 9 invalid settings and the valid edges; `Scope.set_generator()` sends all at first, then only changes (parameters, download, on/off), first off, invalid sends nothing, unknown after close; simulator. 19 tests. | Verification command |
| `tests/test_generator_panel.py` | Stage 125. `parse_frequency()` (10 texts, 6 refused), `format_frequency()`, `step_125()`; panel defaults and Vpp / 2; `FrequencyBox` text, 1-2-5 steps, maximum, refused text; Duty, Amplitude, Frequency enable per wave; amplitude and offset limit each other (also from DC); window: settings at open, a click reaches the device in the worker thread (I-04), off at close; a change during Run keeps the frames; settings sent again after a reconnect. 25 tests. | Verification command |
| `tests/test_measure.py` | Square and sine (with noise) Vpp, mean, RMS, frequency; fractional period; no frequency for DC, under 2 crossings, or under the resolution; clipped flag; empty record. 6 tests. | Verification command |
| `tests/test_records.py` | Round trip (no temporary file stays, upstream keys only); version by channels; depth 65536; a file with the upstream sample header loads; averaged file; 22 bad files and bad depths, missing keys, not JSON, too large, missing file; CSV header and values; `from_frame()`. 34 tests. | Verification command |
| `tests/test_controls.py` | `TIMEBASES` (23, 5 ns to 100 ms); `timebase_rate()` fills 10 divisions and is a valid rate in 1, 2, 4 lane modes, examples; `trigger_code()` with probe and clamp; label formats; stage 090: `timebase_rate()` with depth and position, `format_si()`, depth list and clamp, horizontal position, vertical position is view only, `set_values()`. 12 tests. | Verification command |
| `tests/test_scope.py` | Command lists of `initialize_frontend()`, `apply()` (1, 2, 4 inputs; second call sends nothing), `arm()`, `poll()` (not done, triggered, not triggered in normal mode) against the upstream code. Calibration signature, start address (full memory: end + 8, stage 090), trigger index, frame de-interleave, invalid settings. Stage 100: trigger index from the end address, 2 lanes at 250 MSa/s, and 13 captures measured on the scope (index within 1 sample of the edge). Stage 150: `_match_fullscale()` fallback slope (G-16); a rate too low for the window raises before any write; after a relay write error the next `apply()` sends the route, relays and gain register again; short status and address replies; capture not armed after an error. 66 tests. | Verification command |

## 30. Instruments

| Instrument | Path | Purpose |
|---|---|---|
| `capturecheck` | `.llm/instruments/capturecheck/capturecheck.py` | Hardware check of the product `Scope`. Default: auto captures in 1, 2, 3, 4 channel modes, smallest and largest depth; checks the frame shape and a second `read_frozen()`. `--signal [--scale V/div] [--pp LO HI]`: 5 rising-edge captures of the probe compensation output; checks peak-to-peak, 980–1020 Hz, and trigger index within 10 samples of an edge. Exit 0 = PASS. |
| `voltcheck` | `.llm/instruments/voltcheck/voltcheck.py` | Hardware check of `Calibration` and `decode()`. Checks that no used calibration word is unset and prints the midpoints. Discards the first frame. At 0.5 and 1 V/div, 3 edge-triggered frames of the compensation output: low 0 ± 0.1 V, high 2.0 ± 0.1 V, 980–1020 Hz, no clipping. `--simulated` runs the same checks on `SimulatedScope`. Exit 0 = PASS. |
| `guishot` | `.llm/instruments/guishot/guishot.py` | No scope needed. Renders `MainWindow` offscreen after a Single and saves `scratch/guishot/window.png` (look at it). Runs for 2 s and checks 20–31 frames/s. Exit 0 = PASS. |
| `guilive` | `.llm/instruments/guilive/guilive.py` | Real scope with the user files (`scope_factory()`, stage 135), offscreen window, compensation output on CH1. Single at defaults (0 and 2 div, triggered), 0.5 V/div (4 div), 0.2 ms/div (1000 Hz ± 2 %), falling edge, Normal mode with the level above the signal (no frame), Run frame rate ≥ 20/s. Saves `scratch/guilive/*.png`. Stage 090: CH1 measurements (Vpp `COMP_VPP` 2.08 V ± 0.1 V since stage 135, 1000 Hz ± 2 %); depth 16384 with 4 channels and 65536 with CH1 (length, triggered, edge at 0, Vpp, frequency); position +5 div (rate CLOCK / 306); save, load, replay, CSV. `--replug`: the user disconnects and connects the scope during Run; checks "No device", reconnect, Single. `--events` prints every worker signal. Exit 0 = PASS. |
| `accuracy` | `.llm/instruments/accuracy/accuracy.py` | Real scope, compensation output on CH1 and CH2 (`--signal 3,4` for CH3 and CH4), others open. Sweeps `offset` (every range, 1, 2, 4 lanes, limit 2.5 codes), `gain` (0.5–10 V/div, 3 % from the median, CH1/CH2 2 %), `interleave` (core means at 125 MSa/s to 1 GSa/s, 1 code), `timebase` (frequency at 0.39–25 MSa/s, 0.1 %; rise time), `trigger` (crossing − index, 1 sample up to 250 MSa/s), `zero` (open inputs at all ranges, 1 MSa/s to 1 GSa/s, 0.5 code at ≥ 20 mV/div, 2.5 below), `amplitude` (dithered, 8–30 µs window, 125 MSa/s to 1 GSa/s against 25 MSa/s in the same channel set, 0.5 %). Since stage 106 `interleave` is the dithered amplitude of each sample phase (0.5 code at 500 MSa/s, 0.2 code at 250 MSa/s since stage 107, 1 code at other rates) of the `--signal` channels. Stage 107: `inputs` (4 ADC inputs: each `--signal` channel on each ADC input it can use, 25 and 250 MSa/s, 0.5 and 1 V/div, against the channel alone at 25 MSa/s, 0.25 % and core spread 0.2 code). `--trim PATH` uses a zero trim file, `--gain PATH` a gain match file, `--raw` sends gain ×1 and no match. Exit 0 = all PASS. Known FAILs: G-06 (interleave, amplitude at 1 GSa/s), G-08 (zero at 2 mV/div), offset of untrimmed channels. |
| `gencheck` | `.llm/instruments/gencheck/gencheck.py` | Real scope, generator output on CH1. `sweep` (default): amplitude 0.1–3.5 V (7 %, 10 % at 0.1 V), offset ±2 V and DC ±1.5 V (5 % + 25 mV), square duty 0.5 and 0.3 (0.03), ramp duty 0.5 and 0.9 (0.05), frequency 1 Hz to 25 MHz (0.1 %, amplitude > 0.1 V); `sweep MAX_HZ` stops at that frequency. `keep`: state after close and reopen. `live`: changes while on. `info`: `0x15E0` words and FPGA version. `raw`: one sine and off. Exit 0 = all PASS. |
| `genpanel` | `.llm/instruments/genpanel/genpanel.py` | Real scope, Gen Out on CH1, offscreen window. A plain `Scope` leaves the output on; the window opens and switches it off (panel default); sine 1 kHz 2 Vpp (0.1 %, Vpp −10 to +2 %); square 10 kHz duty 25 % (0.1 %, 0.02); DC 1 V (−2 to +5 %); frequency step during Run (frames continue, 2 kHz); after close a new `Scope` reads a flat CH1. Saves `scratch/genpanel/window-generator.png`. Exit 0 = all PASS. |
| `crosscheck` | `.llm/instruments/crosscheck/crosscheck.py` (helpers `bench.py`, stage 135 `gain.py`) | Real Hantek and FNIRSI 2C53T (stage 130), Gen Out on all channels and the FNIRSI meter. The FNIRSI meter is the DC reference. `info`, `dc` (Hantek gain, generator DC, FNIRSI counts per volt; `--resume`, `--quick`), `dcfit` (no USB), `load`, `amp`, `match`, `rolloff`, `clock`, `restore`. Stage 135: `export` (no USB; writes `volts-cal.json` from `data/dc-fit.csv` and `data/gaincheck-run*.csv`), `gaincheck [--exclude N] [--keep]` (meter only; `--keep` copies the run to `data/`; stage 145 `--small [--coarse C]`: 2, 5, 10 mV/div with a 10 mV/div transfer, `--keep` to `data/gaincheck-small-run<N>.csv`; `export --exclude N`; stage 140 `gentrim` (generator with the trim against the meter and CH1; `export` writes the trim); all 12 ranges with 4 channels, 1 and 2 channels at 0.01, 0.2, 2 V/div; volts of the product `decode()` with the file within ±0.5 % at 0.01–2 V/div, ±1.5 % at the others). Each restores the FNIRSI settings and switches the generator off. Inputs (stage 138): `instruments/crosscheck/data/` (raw passes in `data/raw/`). CSV output in `scratch/crosscheck/`. Handoff: `instruments/crosscheck/handoff.md`. Exit 0 = all PASS. |
| `transportcheck` | `.llm/instruments/transportcheck/transportcheck.py` | Hardware check of the product `Transport`. Open and start-up time, ID string, FPGA version, 3 calibration reads (2 in one session, 1 after reopen) compared, signature check. Saves `scratch/transportcheck/calibration.bin`. Exit 0 = PASS. |
| `usbprobe` | `.llm/instruments/usbprobe/usbprobe.py` | Hardware check. Finds the scope through libusb, prints the descriptors, does the vendor wake, the ping, and the `0x1580` and `0x15E0` info reads. Read only: no bulk transfer. Exit 0 = PASS. |

## 40. How to run

Hardware check, from the workspace root, with the scope connected:

```
cd C:\Users\greenblob\Documents\hantek
uv run --project hantek6254 python .llm\instruments\usbprobe\usbprobe.py
uv run --project hantek6254 python .llm\instruments\transportcheck\transportcheck.py
uv run --project hantek6254 python .llm\instruments\capturecheck\capturecheck.py
uv run --project hantek6254 python .llm\instruments\capturecheck\capturecheck.py --signal --scale 1.0 --pp 1.8 2.2
uv run --project hantek6254 python .llm\instruments\voltcheck\voltcheck.py
uv run --project hantek6254 python .llm\instruments\voltcheck\voltcheck.py --simulated
uv run --project hantek6254 python .llm\instruments\accuracy\accuracy.py [offset gain interleave timebase trigger zero amplitude inputs] [--signal 1,2] [--open] [--trim PATH] [--gain PATH] [--raw]
uv run --project hantek6254 python .llm\instruments\guishot\guishot.py
uv run --project hantek6254 python .llm\instruments\gencheck\gencheck.py [sweep [MAX_HZ] | keep | live | info | raw]
uv run --project hantek6254 python .llm\instruments\guilive\guilive.py [--replug] [--events]
uv run --project hantek6254 python -I -B .llm\instruments\crosscheck\crosscheck.py [info | dc [--resume | --quick] | dcfit | load | amp | match | rolloff | clock | restore | export [--exclude N] | gaincheck [--exclude N] [--keep] [--small [--coarse C]] | gentrim [--meter-square]]
```

Unit tests:

```
cd C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
```
