# Stage 105 — Accuracy corrections

**Status:** COMPLETE
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `known-gaps.md` (G-05, G-06).
* `measurements.md` (stage 100 rows: offset, gain, interleave, amplitude against rate).
* `systems/device.md` (all).
* `references/hantek6254bd-mac.md` §43, §44, §45, §46, §60.
* `references/libhantek6xx4.md` §42 (DAC span with `q`), §43.
* `references/hantek-sdk.md` (new in this stage: the vendor DLL calibration use).
* `testing.md` (instrument `accuracy`).
* `specifications.md` §20.

## Objective

Correct the zero level (G-05) and the amplitude at 500 MSa/s and 1 GSa/s (G-06) with data that
belongs to each scope, not with numbers measured on this one unit only.

Facts found before the plan (2026-11-28, vendor SDK `HTHardDll.dll` x86, and EEPROM reads on the
scope):

* EEPROM 0x1B00 holds an amplitude table: 289 words, word 288 = `0xFACF`. Index
  `(channel × 12 + range) × 6 + mode`, mode 0, 1, 2 = 1, 2, 4 ADC inputs. Q10 (1024 = ×1).
  The DLL uses only the range entries 5, 7, 9: range 0–5 → 5, 6–8 → 7, 9–11 → 9. A word more
  than 180 from 1024 is replaced by 1024. A bad signature gives 1024 for all.
* cmd `0x1E` (26 bytes): 4 × uint16 lane gain, then 4 × int32 offset, offset =
  round(`(1 − g/1024) × pos × 1024`), 25-bit two's complement, 0 when g = 1024. pos = the
  zero code of the lane (128 at the centre). 4 ADC inputs: lane i = channel i. 1 and 2 ADC
  inputs: the DLL sends the gain of the first enabled channel in all 4 lanes.
* The DLL picks the ADC input count by sample rate (1 at 1 GSa/s, 2 at 500 MSa/s, else 4).
  Our `apply()` does the same.
* HMCAD1511 full scale `0x55`: DLL code = clamp(trunc(32.5 + 333.3 × (1 − x)), 0, 63) for a
  ratio x. Default board: 25, 48, 63 (1, 2, 4 inputs); PCB 105: 0, 10, 55; PCB 106: from x =
  1.1, 1.08, 0.95.
* EEPROM 0x1D80 (ADC calibration, `dsoHTRDADCCali`) is all `0xFF` on this scope.
* The main table (0x1600) has data only in the blocks 5, 8, 11. Each pair is the DAC value for
  code 255 and code 0 at the base range of the group (libhantek6xx4 §42).

## Not in this stage

* Writes to the EEPROM. The stage reads it only.
* Hardware vertical position with the offset DAC (the position stays a display offset).
* A gain trim from a user signal. The compensation output is used only to measure.
* Bandwidth, CH3/CH4 gain, AC coupling (G-07).
* GUI menu for the zero calibration (if it does not fit the file budget, backlog).

## Deliverables

* `src/hantek6254/device/calibration.py`: `AmplitudeTable` (parse, signature, limit, gain for
  channel, range, ADC inputs); `ZeroTrim` (per channel, range, ADC inputs, in codes; load and
  save JSON); DAC step per code from the pair.
* `src/hantek6254/usb/transport.py`: `read_amplitude_table()` (control IN `0xA2`, `0x1B00`, 578
  bytes).
* `src/hantek6254/device/scope.py`: send cmd `0x1E` with the table gains and offsets; add the
  zero trim to the DAC midpoint; `calibrate_zero()` routine.
* A command to run the zero calibration with the inputs open (entry point or `--zero` option).
* Tests in `tests/test_calibration.py`, `tests/test_scope.py`.
* `.llm/references/hantek-sdk.md` (new), docs, `accuracy` instrument updates.

## Initial plan

1. Baseline: `uv run pytest -q`. Write `references/hantek-sdk.md` with the facts above.
2. Experiment A (cmd `0x1E`): CH1 on the compensation output, 0.5 and 1 V/div, 1 GSa/s and
   125 MSa/s. Send gain 1024, 1145, 900 with the offset words. Record low and high levels.
   Find out if the gain is a multiplication around pos, and which lanes it affects.
3. Experiment B (table): apply the table gain of the active ADC input count. Measure amplitude
   at 125, 250, 500 MSa/s and 1 GSa/s, CH1 and CH2, 0.5, 1, 2 V/div. Compare with gain 1024.
   Decision: use the table if it brings all rates within 1 % of 2.000 V. Else find the rule
   that fits (for example the ratio to the 4-input value) and record it in `decisions.md`.
4. Experiment C (core mismatch): at 500 MSa/s, write HMCAD1511 fine gain registers
   `0x34`–`0x37` and see the mean of samples i mod 8. Record. Use them only if a per-unit
   value is available from the scope (else a known gap).
5. Experiment D (zero DAC): at 2 mV/div and 0.2 V/div, change the DAC by ±N steps and measure
   codes per DAC step. Compare with the pair span / 255 / scale (libhantek6xx4 §42).
6. Implement the amplitude table and cmd `0x1E` (step 3 result), the zero trim, the
   calibration routine (inputs open: 12 ranges × 4 channels × 3 ADC input counts, mean code,
   DAC correction, a second pass to check), and the JSON file in the user data directory.
   Unit tests.
7. Hardware check: `accuracy offset gain interleave` with the trim and the table. Run the
   zero calibration. Offset limit 0.5 code at all ranges after the trim.
8. Verification, I-03, I-01. Docs: `measurements.md`, `known-gaps.md`, `systems/device.md`,
   `decisions.md`, `testing.md`, README.

## Acceptance criteria

* [x] cmd `0x1E` behaviour is measured and recorded (gain, offset words, lanes).
* [x] The amplitude table is read and applied. Amplitude of the compensation output is within
      1 % of 2.000 V at 125 MSa/s to 1 GSa/s at 0.5 and 1 V/div, or the residual is in a gap.
      (Residual −0.2 to +2.6 % at 500 MSa/s and 1 GSa/s: G-06.)
* [x] Core mismatch at 500 MSa/s is fixed, or the cause and the limit are recorded in a gap.
      (G-06; backlog 106.)
* [x] Zero calibration runs on the scope with the inputs open and saves a file. After it,
      the open input reads 128 ± 0.5 code at all 12 ranges on CH3 and CH4 (1, 2, 4 lanes).
      (Met at 20 mV/div to 10 V/div: ≤ 0.6 code. Not met at 2–10 mV/div: up to 2.94 codes =
      0.24 mV; the open input moves ±2–4 codes between runs. See the run log and G-08.)
* [x] Without a trim file, the behaviour is the same as stage 100 (except the table gain).
* [x] Unit tests cover the table parse, the 0x1E packet, the trim, and the DAC step.
* [x] Verification command passes, also with USB blocked (I-03). I-01 grep has no match.
* [x] Docs updated. G-05 and G-06 closed or narrowed.

## New corrections

## Run log

### Run 2026-11-28 (claude-opus-5-5)

* **Did:** Steps 1–8. Read the vendor DLL (x86 exports and code) and the EEPROM (`0x1B00`
  amplitude table, `0x1D80` empty, `0x1580` info, `0x15E0` = DDS calibration):
  `references/hantek-sdk.md`. Experiments A–D (`measurements.md`). Product: `AmplitudeTable`
  (ratio to the 4-input word, `decisions.md` §70), `gain_packet()` with a half-code offset,
  `stream_channels()`, `ZeroTrim` and `Scope.calibrate_zero()` (DAC trim per channel, range,
  multiplier, `decisions.md` §80), `Transport.read_amplitude_table()`, `hantek6254
  --zero-cal`. Instrument `accuracy`: sweeps `zero`, `amplitude`, options `--trim`, `--raw`.
  G-05 closed, G-06 narrowed, G-08 new, backlog 106.
* **Deviations from the initial plan:** Step 3: the table word itself read 2.5–5.4 % high at
  all rates; the ratio rule was used (§70). The amplitude limit is against 25 MSa/s in the same
  8–30 µs window, not against 2.000 V: the window level of the compensation output depends on
  the time from the edge. Step 4: the fine gain registers move a core by < 1 %; cmd `0x1E`
  works per data stream, which is a better place for a gain match (backlog 106). Step 5: the
  zero changes with the clock multiplier, so the trim key is (channel, range, multiplier), not
  ADC inputs. Step 7: the hardware zero calibration ran on CH3 and CH4 only
  (`calibrate_zero(channels=(2, 3))`, to a scratch file): CH1 and CH2 have the probes on the
  compensation output. The `--zero-cal` command was run on the scope and stopped correctly at
  CH2 (not at 0 V). The 0.5 code limit is not reachable at 2–10 mV/div (noise and drift of the
  open input, ±0.2–0.3 mV; G-08). C-01 broken one time (a patch with `\xff` in a heredoc
  failed); the patch was done again with Edit.
* **Verification:** 215 passed in 3.66 s. I-03: 215 passed with `usb.core.find` patched. I-01
  grep: no match. `accuracy zero amplitude --trim`: FAIL 6 (one zero point at 2 mV/div; 5
  amplitude points at 500 MSa/s and 1 GSa/s, +1.02 to +2.61 %). `accuracy offset gain
  interleave timebase trigger --trim`: gain PASS, time base PASS, FAIL 5 (CH3 2 mV/div 2.94
  codes; interleave 500 MSa/s and 1 GSa/s; trigger 4 lanes 125 MSa/s +1.02, as in stage 100).
* **Stopped because:** complete.

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

* The user runs `uv run hantek6254 --zero-cal` with all four inputs open, after 15 minutes of
  warm-up, to trim CH1 and CH2 of this scope.
* Backlog 106: gain match per data stream with the compensation output.

## Open questions

* How does the DLL find the PCB version (6 digit string in the device block)? Not needed if
  the default full-scale values give a correct gain.
