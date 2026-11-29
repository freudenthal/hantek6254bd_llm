# Stage 090 — Measurements, export, and replay

**Status:** COMPLETE
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `systems/gui.md` (all).
* `systems/acquisition.md` (all).
* `references/hantek6254bd-mac.md` §48, §51–§54.
* `testing.md` (test file table and instruments).
* `specifications.md` §20.

## Objective

Give the user numbers and files from a capture. The window shows automatic measurements and
cursors. The user sets the record depth, the horizontal position, and a vertical position for
each channel. The user saves a capture as a `.hk6254` record in the upstream format, opens a
record again (replay), and exports a capture as CSV.

## Not in this stage

* Hardware trigger position (the capture window, cmd `0x10`, keeps the trigger at the record
  centre). The horizontal position changes the sample rate and the view only.
* Hardware offset DAC. The vertical position moves the trace on the screen only (as upstream).
* Averaging, FFT, math channels, measurement statistics, setup files.
* Gain and timing accuracy (stage 100).

## Deliverables

* `src/hantek6254/analysis/` (new): `measure.py` (`Measurement`, `measure()`), `records.py`
  (`Record`, `RecordError`, `Record.from_frame()`, `save()`, `load()`, `waveform()`,
  `write_csv()`).
* `gui/controls.py`: depth list, horizontal position, vertical position for each channel,
  `set_values()` to show a record's settings, probe ×100 (upstream records use it).
* `gui/cursors.py` (new): time and voltage cursors, readout.
* `gui/window.py`: measurement table, File menu (Open record, Save record, Export CSV), replay
  state, redraw of the last capture after a control change.
* `gui/worker.py`: `frame_ready` also sends the raw `Frame`.
* `gui/app.py`: optional record path argument.
* Tests: `tests/test_measure.py`, `tests/test_records.py`, more in `test_controls.py` and
  `test_gui.py`.
* `.llm/instruments/guilive/guilive.py`: steps for depth, measurements, save and replay.
* `README.md`.

## Initial plan

1. `analysis/measure.py`. `measure(volts, rate)` gives max, min, peak-to-peak, mean, RMS, and
   frequency and period. Frequency: rising crossings of the mid level `(max + min) / 2` with a
   hysteresis of 10 % of peak-to-peak (numpy, no Python loop over samples). Crossing time by
   linear interpolation. Frequency = (crossings − 1) × rate / (last − first). Fewer than 2
   crossings, or peak-to-peak below 2 codes: no frequency. The measurement uses the full record.
2. `analysis/records.py`. Keys and checks as upstream `waveform.py`: `version` (1 if channels
   are `1..n` and `n != 3`, else 2), `raw` (base64, one per channel), `rate`, `scales` (V/div at
   the BNC, 4), `probes` (4), `couplings` (4), `source` (0-based), `slope`, `level` (volts at
   the probe tip; upstream threshold `128 + 25 × level / (scale × probe)`), `trigger_index`,
   `time_div`, `channels` (1-based). Optional `averages` and `average` (codes, floats) on load.
   No other keys, so upstream loads our files. Save: compact JSON, `allow_nan=False`, a
   temporary file then `os.replace`. Load: size limit 8 MB, every upstream check, `RecordError`
   with a clear message. CSV: header `time_s, CHn_V..., CHn_code...` as upstream.
3. Controls. Depth: the values of `depths_for(lanes)`. If a channel change makes the depth too
   large, use the largest valid depth. Horizontal position in divisions (−50 to +50, step 0.5):
   the time at the screen centre. `timebase_rate(tdiv, lanes, depth, position)`: the highest
   rate ≤ `depth / (10 × tdiv + 2 × |position| × tdiv)`, so the record (trigger at the centre)
   covers the screen. Vertical position for each channel in divisions (−5 to +5, step 0.1).
4. Window. Trace y = volts / (V/div now) + position. The last capture is drawn again after each
   control change (stopped trace and replay follow V/div and position). Level line = level /
   scale + position of the source, bounds clipped to the screen. x range = position ± 5 div.
   `curve.setDownsampling(auto=True, method="peak")` and `setClipToView(True)` for 65536 points.
5. Measurement table under the plot: CH, Vpp, Max, Min, Mean, RMS, Freq, Period. A channel with
   codes at 0 or 255 shows "Clipped". Update at most every 0.25 s while Running, and at once in
   Single, at Stop, and at replay.
6. Cursors (`gui/cursors.py`): mode Off, Time, Voltage; channel for the voltage cursors. Two
   movable lines. Readout: t1, t2, Δt, 1/Δt, or V1, V2, ΔV in volts of the channel (V/div and
   position now).
7. Files. Worker emits `frame_ready(frame, wave, scales)`. The window keeps the last capture and
   the trigger source, edge, level, and time/div at its arrival. File menu: Open record
   (Ctrl+O), Save record (Ctrl+S), Export CSV (Ctrl+E). Save and Export need a capture. Open:
   Stop, load, `set_values()` (channels, V/div, coupling, probe, nearest time/div, depth if
   valid, source, edge, level), draw, state "Replay: <file name>". Run or Single goes back to live.
   Errors show in the status bar and in a message box. `hantek6254 <file>` opens a record at
   start.
8. Tests: measurements of known signals; record round trip, a file with the upstream sample
   header (rate 801282.05, scales 0.1/0.2/0.5/0.5, level 0.11, trigger index 2050, version 1),
   version 2 files, every load error, CSV; controls; GUI with patched file dialogs.
9. `guilive`: depth 16384 with 4 channels (one 65536-byte read) and depth 65536 with CH1 only:
   frame length, triggered, edge at t = 0; CH1 measurements (Vpp 2 V ± 5 %, 1000 Hz ± 2 %);
   save a record, load it, compare raw bytes; horizontal position +5 div halves the rate.
10. README, verification, I-01 grep, I-03 check, docs.

## Acceptance criteria

* [x] `measure()` gives Vpp, mean, RMS, and frequency of test signals within 1 % (frequency
      within 0.5 %), and no frequency for DC.
* [x] A record saved by the app loads with the same raw bytes and settings. A file in the
      upstream layout (the sample header values) loads. Every upstream check rejects a bad file.
* [x] CSV export has the upstream header and one row for each sample.
* [x] The window shows the measurement table and time and voltage cursors with correct values
      on the simulated device.
* [x] Depth, horizontal position, and vertical position work in the window (tests).
* [x] Open record shows the record (replay). Run goes back to live.
* [x] On the scope (`guilive`): depth 16384 (4 ch) and 65536 (CH1) give full triggered frames;
      CH1 Vpp and frequency in limits; save and load give the same bytes.
* [x] Verification command passes, also with USB blocked (I-03). I-01 grep has no match.

## New corrections

## Run log

### Run 2026-11-28 (claude-opus-5-5)

* Wrote this stage file from `backlog.md` 090. Baseline: 126 passed in 2.76 s. Upstream
  `waveform.py`, `scope.py` (level lines), and the `SAMPLE-CH1-CH2.hk6254` header read at
  commit `f547697`: `level` is volts at the probe tip.
* Steps 1–8 as planned. Deviations: the worker emits `frame_ready(frame, wave, probes)` (not
  scales), because the window draws with the V/div of now. `format_si()` added (rounds before
  the prefix: 999.99 Hz is "1 kHz"). `test_measure` uses whole periods (mean and RMS of the
  full record). Tests use `getOriginalDataset()` (clip to view). The test fixture calls
  `deleteLater()` and the app sets `WA_DeleteOnClose`: a garbage-collected window printed a
  pyqtgraph "ViewBox has been deleted" error. Window 1400 × 760, side panel 380 px.
* Step 9 deviation: first `guilive` run FAIL at steps 9 and 10 (1097.6 Hz and 1081.9 Hz). Cause:
  in a full-memory record the scope writes 8 bytes after the end address; the first 8 bytes
  were the newest data (a false edge). Fix in `device/scope.py`: start = end + 8
  (`FULL_MEMORY_OVERRUN`). Second run: steps 1–12 PASS. Trigger index check: ±0.6 samples at
  1.6–12.5 MSa/s; up to one sample group off at 31–250 MSa/s at every depth (not caused by
  this stage; moved to stage 100).
* Step 10: 180 passed in 4.02–4.49 s (4 runs). I-03: 180 passed with `usb.core.find` patched
  to raise. I-01 grep: no match. README and THIRD_PARTY_NOTICES updated.
* Exit: product `3ba9876`. Docs: `systems.md`, `systems/analysis.md` (new), `systems/gui.md`
  (rewritten), `systems/device.md`, `testing.md`, `measurements.md`, `specifications.md` §20,
  §30, `backlog.md` (090 removed, two items added to 100), `todo.md`, root `readme.md`.

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

* Hardware trigger position (cmd `0x10` before and after values) would keep the full sample
  rate when the horizontal position is not 0. Not done: the capture window constants are not
  verified.
* The status bar label can cut "Replay: <name>" when the window is narrow. The message label
  also shows "Opened <name>".
* Measurements on the screen part only, and cycle mean and RMS.
* A ground marker for each channel when the vertical position is not 0.

## Open questions

* Trigger index error at 31–250 MSa/s (up to 8 samples). Is the 142 ns delay or the phase
  byte wrong at high rates? Stage 100.
* The upstream `SAMPLE-CH1-CH2.hk6254` file was not loaded (only its header was read). Stage
  100 can download it, with the user's permission, and load it.
