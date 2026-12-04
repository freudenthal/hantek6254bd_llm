# Stage 250 — Clip flag at a stream gain that is not 1024

**Status:** COMPLETE
**Updated:** 2026-12-04
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `todo.md`, `corrections.md` (C-01, C-03).
* `known-gaps.md` row G-19.
* `decisions.md` §70 Amplitude table as a ratio to the 4-input value only.
* `systems/device.md` (16 KB): the Stage 105 and Stage 106 bullets of "Inputs and outputs"
  and the Stage 105 bullet of "Behaviour on the scope" only (`grep -n "Stage 10[56]"`).
* `systems/acquisition.md` (4 KB) and `systems/analysis.md` (4 KB).
* Product, at the step that needs it: `device/calibration.py` `gain_packet()` (lines
  245–258 on 2026-12-03), `device/scope.py` `apply()` and `stream_gains()` (lines 320–397),
  `acquisition/decode.py` (63: the clip test), `analysis/records.py` (106: the clip test of
  a loaded record), `acquisition/simulated.py` 140.
* `.llm/instruments/capturecheck/capturecheck.py` (as the model for a new instrument).
* Boot read: about 34 KB at the 2026-12-03 sizes with the named parts only.

## Objective

`decode()` and `Record.waveform()` set "Clipped" when a channel has code 0 or 255
(G-19). cmd `0x1E` multiplies each stream by gain / 1024 and adds an offset, and the FPGA
truncates (decision §70). With 4 ADC inputs (up to 250 MSa/s) every gain is 1024, so the
test is right. With 2 ADC inputs (500 MSa/s) and 1 ADC input (1 GSa/s) a stream gain can be
another value (`adc_inputs = min(4, 8 // multiplier)`, `scope.py` 327; `stream_gains()`
385–397). Then a saturated ADC can give a code that is not 0 or 255, and a clipped signal
shows no flag. ASSUMPTION: not measured.

Measure what the FPGA gives for a saturated input at a gain that is not 1024: a clamp to
0–255 after the multiply, a wrap, or the scaled limit codes. Then make the flag right for
every mode, in live frames and in saved records, and close G-19.

Prediction from `gain_packet()` (check it in step 2): out = floor(code × g / 1024 +
offset), offset = (1 − g / 1024) × 128 + 0.5. For g = 1000 a saturated 255 gives 252, so the
test `== 255` misses it. For g > 1024 the result passes 255: clamp or wrap is not known.

## Bench

* Hantek CH1 (probe ×1, or a BNC cable) on Gen Out. CH2 on Gen Out too for the 2-channel
  case if the user has the cable; else CH1 alone. Inputs 3, 4 open. No FNIRSI.
* The user does the cabling. Ask before the first run. One program at a time on the scope.
* Signal: the scope generator, DC +3.0 V and −3.0 V, at 0.5 V/div (±6 divisions: the ADC
  range is about ±5.1 divisions). This is the smallest overdrive that saturates. Do not use a
  smaller V/div. ASSUMPTION: ±3 V at 0.5 V/div is within the input rating (stage 130 put up
  to ±3.4 V on all channels at other ranges with no fault).

## Not in this stage

* G-20 (trigger index at 500 MSa/s and 1 GSa/s), G-06 interleave, the gain values
  themselves.
* The 4-input path (its gains stay 1024; it is the control case only).
* A clip indication in the plot (the table "Clipped" column stays the only one).
* AC coupling (backlog 400), the volts correction.

## Deliverables

* `.llm/instruments/clipcheck/clipcheck.py` (new, < 40 KB): for each case it prints the
  mode, the rate, the ADC inputs, the stream gains (`scope._gains`) and offsets, and per
  channel: min code, max code, the 3 most frequent codes at each end, the predicted limit
  codes from `gain_packet()`, and `decode().clipped`. Cases:
  * A: bare `Scope` (no user file: table ratio on every stream) and B: `scope_factory()`
    (C-03: the application gains);
  * CH1 alone at 1 GSa/s, 500 MSa/s and 25 MSa/s (control), CH1 + CH2 at 500 MSa/s (if
    cabled);
  * generator DC +3.0 V, then −3.0 V, then output off (0 V, not clipped);
  * the generator off at the end, also after an error.
  Exit 0 = every saturated case flagged and every 0 V case not flagged (after the fix).
  `--before` prints the same data with no PASS/FAIL (for the measurement of step 3).
* A decision in `decisions.md` §190 from the step 3 result. Expected shape (change it if the
  data says so):
  * `Frame` carries the limit codes of each channel (`clip_codes`, a pair per channel,
    from the gains and offsets that `apply()` sent; (0, 255) at gain 1024). `decode()`
    flags a channel at or past its limit codes.
  * `Record` keeps the limit codes. The file gets an optional key (like `gains`, stage 135)
    only when a pair is not (0, 255); `load()` checks it; with no key the pair is (0, 255).
  * `SimulatedScope` frames have (0, 255).
* Product code and tests for the decision: `device/scope.py`, `acquisition/decode.py`,
  `analysis/records.py`, `acquisition/simulated.py` as needed; tests in
  `tests/test_scope.py`, `tests/test_decode.py`, `tests/test_records.py` (limit codes from a
  gain, the flag at the limit, a record round trip with and without the key, a bad key).
* `known-gaps.md`: G-19 to `known-gaps-closed.md` with the measured codes. If the fix is
  partial, keep G-19 open with the new facts.
* Records: `systems/device.md`, `acquisition.md`, `analysis.md`, `testing.md` (§20 counts,
  §30 and §40 `clipcheck`), the product README (Measurements "Clipped", Files if the record
  key is new), `todo.md`, `measurements/stages-110-on.md`, the stage file, the root
  `readme.md` row.

## Initial plan

1. Boot. Baseline `uv run pytest -q` in `hantek6254\`. Read the Required reading.
2. Desk (no USB). Write a scratch script (C-01) that prints, for gains 900 to 1150 in steps
   of 25, the out codes that `gain_packet()` predicts for ADC codes 0 and 255 (no clamp,
   clamp to 0–255, wrap modulo 256). The real gains of this scope come from the amplitude
   table in EEPROM, which only `open()` reads: `clipcheck` prints them in step 3. Write
   `clipcheck.py` so that it compares each measured end code with the three predictions.
3. Write `clipcheck.py`. Ask the user for the bench (Bench). Run `clipcheck --before`.
   Record the codes. Decide clamp, wrap, or scaled limit codes. Write `decisions.md` §190.
4. Implement the decision with tests. `uv run pytest -q` after each file.
5. Run `clipcheck` (A and B). All saturated cases flagged, all 0 V cases not flagged. Ask
   the user before each run; switch the generator off at the end.
6. Checks: `uv run pytest -q`, the I-03 check (`conftest.py` guard if stage 230 is done,
   else the scratchpad `i03.py`), I-01 grep, `find .llm -name '*.md' -size +40k`,
   `find .llm/instruments -size +40k`.
7. Records. Commit the product, then `.llm`. Delete the stage scratch. Tell the user that
   the bench can go back to CH1 on the compensation output.

## Acceptance criteria

* [x] The step 2 prediction table and the measured stream gains of cases A and B are in
      the run log.
* [x] `clipcheck --before` output (min, max, end codes per case) is in the run log, and
      `decisions.md` §190 names clamp, wrap, or scaled limit codes from it.
* [x] `clipcheck` exit 0: at 1 GSa/s and 500 MSa/s (and 2 channels if cabled), DC ±3 V at
      0.5 V/div is flagged in cases A and B; 0 V is not flagged; 25 MSa/s control flagged.
* [x] A saved and loaded record of a clipped 1 GSa/s frame shows "Clipped" (unit test, and
      one record saved by `clipcheck` and loaded with `Record.load()`).
* [x] A record with limit codes (0, 255) has no new key (upstream keys and `gains` only).
* [x] `uv run pytest -q` passes with more tests than the baseline; I-03 and I-01 pass.
* [x] G-19 is closed (or kept open with the measured facts and a reason).
* [x] The systems documents, `testing.md` and the README name the new behaviour; both
      `find` commands give no new file.

## New corrections

## Run log

### Run 2026-12-03 to 2026-12-04 (claude-opus-5-5)

* **Did:** Gate: stage 230 COMPLETE. Baseline `uv run pytest -q`: 441 passed in 9.72 s.
  Step 2 (scratch `predict.py`, no USB): out = floor((code × g + offset) / 1024). Gain 900:
  16/240; 950: 9/246; 1000: 3/252; 1025: 0/255; 1050: −3/258 (clamp 0/255, wrap 253/2);
  1100: −9/264 (clamp 0/255, wrap 247/8); 1150: −16/271 (clamp 0/255, wrap 240/15); code 128
  stays 128. Step 3: new `clipcheck`. Bench: CH1 and CH2 on Gen Out (the user). `--before
  --two`: case A gains 1 GSa/s 1107 ×4, 500 MSa/s 1040, 1040, 1052, 1052, 25 MSa/s 1024;
  case B 1 GSa/s 1024, 500 MSa/s CH1 1024, 1024, 1034, 1034, CH1 + CH2 1024. ±3 V gave all
  4096 codes 255 or 0 in every mode and both cases (flagged); off: 128–130 (not flagged).
  So the FPGA clamps; this unit has no gain below 1024. `--force 1000` and `--force 960`
  (case A, CH1 1 GSa/s and 25 MSa/s): 252/3 and 247/8, exactly the prediction, `clipped`
  False: G-19 is real for a gain below 1024. Decision §190 (clamp, scaled limit codes
  below 1024). Step 4: `limit_codes()`, `clip_codes()`, `gain_offset()` in
  `device/calibration.py`; `Frame.clip_codes`; `poll()` fills it from `_gains` and
  `stream_channels()`; `decode()` and `Record.waveform()` flag at or past the pair;
  `Record.clip_codes`, file key `clip_codes` only when not (0, 255), checked at load. 14
  tests (scope 3, decode 1, records 10). Step 5: `clipcheck --two --record`: PASS (A and B,
  32 channel captures; both records load "Clipped", no `clip_codes` key). `--force 1000
  --record`: PASS, `clip_codes` (3, 252), the record has the key and loads "Clipped".
  `--force 960`: PASS, (8, 247). Generator off after each run.
* **Deviations from the initial plan:** `clipcheck --force GAIN` is new (the user agreed
  before each run): this unit's table gives no gain below 1024, so the case of G-19 needed a
  forced cmd `0x1E` (volatile, no EEPROM write). After the fix `--force` gives PASS/FAIL.
  `poll()` makes the limit codes from the gains that were sent last, not `apply()`: so they
  are also right after the gain calibration (`autocal`) and a forced gain. `SimulatedScope`
  is not changed: the `Frame` default is (0, 255). The `--help` parse check was stopped once
  by the user; no USB. The session ended once during a bench question; I asked again.
  Optional fix (`capturecheck` prints `scope._gains`): not done.
* **Verification:** `uv run pytest -q`: 455 passed in 11.46 s. `counts.py` (scratch): 17
  files OK, 455. I-03: the `conftest.py` guard. I-01 grep: no match. `find .llm -name '*.md'
  -size +40k`: nothing; `find .llm/instruments -size +40k`: the 4 crosscheck data files
  only. `clipcheck.py` 8.4 KB.
* **Stopped because:** complete.

## Mandatory actions for the next run

* None: the stage is complete. The bench can go back to CH1 on the compensation output.

## Optional fixes

* `capturecheck`: print `scope._gains` in its default mode.

## Open questions

* None.
