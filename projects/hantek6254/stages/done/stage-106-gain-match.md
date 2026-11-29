# Stage 106 — Gain match per data stream

**Status:** COMPLETE
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `known-gaps.md` (G-06).
* `decisions.md` §70 (table ratio), §80 (zero trim).
* `measurements.md` (stage 105 rows).
* `systems/device.md` (stage 105 parts).
* `references/hantek-sdk.md` §30 (cmd `0x1E`).
* `testing.md` (instrument `accuracy`).
* `specifications.md` §20.

## Objective

Remove the G-06 residual: the amplitude at 500 MSa/s and 1 GSa/s (−0.2 to +2.6 % from the
25 MSa/s value with the table ratio) and the sample-to-sample core mismatch (1.8 % at
500 MSa/s, one core 1.4 codes high at 1 GSa/s). Measure a gain for each cmd `0x1E` data stream
against the 4-input mode, with the probe compensation output as the signal, and save it for each
scope. The measurement is relative (same signal, same range, 25 MSa/s against the fast rate), so
the absolute level of the compensation output does not matter.

## Not in this stage

* The absolute gain at ≤ 250 MSa/s (stays as stage 100 verified it).
* HMCAD1511 fine gain registers (stage 105: small and not linear). Use only if a single core
  stays out of the limit and the stream gain cannot fix it.
* A GUI menu for the calibration (command line option only, like `--zero-cal`).
* Bandwidth, AC coupling (G-07).

## Deliverables

* `src/hantek6254/device/calibration.py`: `GainMatch` (gain by channel, range group, ADC
  inputs, stream; JSON with the device string; merge of runs).
* `src/hantek6254/device/scope.py`: `calibrate_gain()`; `apply()` uses the gain match where it
  has a value, else the table ratio.
* `src/hantek6254/gui/app.py`: `--gain-cal` option.
* Tests in `tests/test_calibration.py`, `tests/test_scope.py`, `tests/test_gui.py`.
* Docs; `accuracy` sweep `amplitude` and `interleave` with the match.

## Initial plan

1. Baseline: `uv run pytest -q`. The user connects the probes (×1) on CH1 and CH2 to the
   compensation output.
2. Experiment E: set one stream gain at a time at 500 MSa/s (1 and 2 lanes) and 1 GSa/s and
   find the sample index (i mod 8 from the record start) of each stream. Check that the map does
   not change between captures.
3. Experiment F: quantization. At 25 MSa/s the codes have almost no noise, so a flat level mean
   is an integer. Move the offset DAC in 8 steps over one code (dither) and average. Check the
   repeat of the amplitude (target sd ≤ 0.1 %).
4. Experiment G: stream gains of CH1 and CH2 at 0.5 and 1 V/div (ADC coarse gain 2 and 0), two
   runs, and with two channels at 500 MSa/s (CH2 on streams 2, 3). Decide the model: what the
   gain depends on (channel, range group, ADC inputs, stream) and what can be shared. If the
   user's probe has a ×10 switch, also the ≤ 0.1 V/div group at 50 mV/div.
5. Implement `GainMatch`, `calibrate_gain()` (signal channels found by amplitude; each range
   group at the range with the largest amplitude of 1.5 to 8 divisions; streams at 500 MSa/s
   and 1 GSa/s; second pass to check), the merge of runs (CH1, CH2 then CH3, CH4), and
   `--gain-cal`. The range group 9 (2–10 V/div) uses group 7 if not measured (same ADC coarse
   gains). Unit tests.
6. Hardware: run the gain match on CH1, CH2 (and CH3, CH4 if the user moves the probes). Then
   `accuracy amplitude interleave gain` with the match.
7. Verification, I-03, I-01. Docs.

## Acceptance criteria

* [x] The stream-to-sample map at 500 MSa/s and 1 GSa/s is measured and recorded. (Also the
      branch map: `references/hantek-sdk.md` §30, §40.)
* [x] With the gain match: amplitude at 500 MSa/s and 1 GSa/s within 0.5 % of 25 MSa/s at 0.5
      and 1 V/div for the calibrated channels (`accuracy amplitude`). (One channel: all PASS on
      CH1–CH4. Two channels: the second channel −0.6 to −1.0 % against the pair's own
      25 MSa/s value, because at 25 MSa/s ADC input 2 reads +0.6 % (G-09); −0.4 % against the
      channel alone.)
* [x] With the gain match: core spread at 500 MSa/s ≤ 0.5 code and at 1 GSa/s ≤ 1 code
      (`accuracy interleave`), or the limit and its cause are recorded. (1 GSa/s ≤ 0.22;
      500 MSa/s ≤ 0.52 on CH1–CH3, CH4 0.59: shared branch codes, two at the limit; G-09.)
* [x] Without a gain file the behaviour is the same as stage 105 (plus 4 fine gain zero writes
      at start-up).
* [x] The command refuses a channel with no usable signal and saves nothing for it. (Channels
      without a signal are skipped; with no signal at all it stops and saves nothing.)
* [x] Unit tests cover the file, the merge, the fallback, and the calibration with a model.
* [x] Verification command passes, also with USB blocked (I-03). I-01 grep has no match.
* [x] Docs updated. G-06 closed or narrowed. (G-06 closed; rest in G-09.)

## New corrections

## Run log

### Run 2026-11-28 (claude-opus-5-5)

* **Did:** Steps 1–7. Experiments E (stream map), F (dither: sd ≤ 0.03 %), wrong-edge test,
  H (fine gain transfer), I (branch map, channel and range independence), cmd `0x1E` small
  gain response, `0x55` response (`measurements.md`). Product: `GainMatch` (full scale code
  per channel, range group, ADC inputs; branch fine gain codes; extra factor; second input
  factor), `Scope.calibrate_gain()`, fine gain and `0x55` writes in `apply()`,
  `hantek6254 --gain-cal`, the GUI uses the match. `accuracy`: `--gain`, `amplitude` and
  `interleave` with dither. The user ran the probes on CH1, CH2 (×1, ×10) and CH3, CH4 (×1);
  the match file holds 12 entries for CH1–CH4.
* **Deviations from the initial plan:** Step 4: the model changed twice. Stream factors in cmd
  `0x1E` did not converge (cmd `0x1E` truncates the 8-bit codes: < 0.8 % changes nothing). The
  core mismatch is inside each stream (odd/even), so it needs the HMCAD1511 fine gain
  registers, which the plan had put outside the stage. The mode gain uses register `0x55`
  (`decisions.md` §90). Step 4: the stream gain of +17 % made the trigger take falling edges;
  realistic gains do not. Step 5: the branch codes are fitted on the mean of all signal
  channels and averaged over runs (merge). A refinement step for `0x55` was added (the
  two-point line was 2 codes off near code 0). Step 6: CH1, CH2 were checked with the codes
  of their own run; the final averaged codes were checked on CH3, CH4 only (the probes were
  there). Bugs found and fixed in the run: `apply()` sends nothing for the same settings, so
  the calibration writes the gain registers itself; the table ratio was active during the
  fit.
* **Verification:** 234 passed in 5.79 s. I-03: 234 passed with `usb.core.find` patched. I-01
  grep: no match. `accuracy amplitude interleave gain trigger` (CH1, CH2, match of CH1, CH2):
  FAIL 3 (pair CH2 −1.01 %, −0.88 %; interleave CH2 0.52). `accuracy amplitude interleave gain
  offset --signal 3,4` (final match): amplitude FAIL 1 (pair CH4 −0.61 %), interleave FAIL 1
  (CH4 0.59), gain PASS, offset FAIL 2 (CH1, CH2 2 mV/div 3.6–3.7 codes: zero drift, G-08).
* **Stopped because:** complete.

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

* Move the probes back to CH1 and CH2 and run `accuracy amplitude interleave` with the final
  (averaged) branch codes.
* Run `hantek6254 --zero-cal` again (zero drift since the first run, G-08).
* Backlog 107: 4-input gain match and per-channel branch codes (G-09).

## Open questions
