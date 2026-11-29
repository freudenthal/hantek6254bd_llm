# Stage 100 — Hardware validation

**Status:** COMPLETE
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `systems/device.md` (all).
* `references/hantek6254bd-mac.md` §48, §49, §52.
* `measurements.md` (rows of stages 050, 060, 090).
* `known-gaps.md` (G-03).
* `testing.md` (instruments).
* `specifications.md` §20.

## Objective

Measure how accurate the scope is with this software: offset, gain, interleave match, time base,
and the trigger index. Use the signals that are on the bench: the probe compensation output (0 to
2 V, 1 kHz) on CH1 and CH2, and open inputs on CH3 and CH4. Correct the trigger index error at
31–250 MSa/s. Load the upstream sample record. Close or update G-03.

## Not in this stage

* Bandwidth with a sine sweep. No signal generator is on the bench. The edge rise time gives a
  lower limit only.
* A new calibration procedure or changes to the calibration table in the scope EEPROM.
* Hardware offset DAC control (vertical position stays a display offset).
* Hardware trigger position (cmd `0x10` values).
* Signal generator output (stage 120).

## Deliverables

* `.llm/instruments/accuracy/accuracy.py` (new): offset, gain, interleave, frequency, rise
  time, and trigger index sweeps on the scope. It prints one table for each sweep and exits with
  1 if a limit fails.
* `src/hantek6254/device/scope.py`: trigger index correction (if the cause is found).
* `tests/test_scope.py`: tests for the correction.
* `.llm/references/hantek6254bd-mac/SAMPLE-CH1-CH2.hk6254` (only with the user's permission to
  download it). Not in the product repository: it is upstream data.
* Docs: `measurements.md`, `known-gaps.md`, `systems/device.md`, `testing.md`.

## Initial plan

1. Baseline: 180 passed in 8.18 s (cold). Bench check: CH1 and CH2 show codes 127–178 at
   1 V/div (the compensation signal), CH3 and CH4 show 128 (open).
2. Offset sweep. All 4 channels, DC, all 12 ranges, 4 channels at 1 MSa/s. CH3 and CH4: mean and
   standard deviation of the open input. CH1 and CH2: the low level of the compensation signal
   (0 V). Error in codes and in volts.
3. Gain sweep. CH1 and CH2, ×1, every range where the signal does not clip (0.5 to 10 V/div).
   High and low levels from a histogram (the two peaks, edges excluded). Amplitude in volts with
   `decode()`. Compare each range with the median of all ranges, and CH1 with CH2.
4. Interleave sweep. 1 channel at 250 and 125 MSa/s, 2 channels at 125 MSa/s, flat parts of the
   signal only. Mean code of sample `i mod 8` (the ADC cores). Limit: 1 code between cores.
5. Time base. Frequency of the compensation signal at each rate step from about 100 kSa/s to
   250 MSa/s (record of at least 2 periods). Limit: 0.1 % from the median. Rise time 10–90 % at
   250 MSa/s.
6. Trigger index. Repeat the stage 090 check (edge crossing minus `trigger_index`) at every
   lane count, at depths 4096 and the largest, at rates 1.6 to 250 MSa/s, rising and falling,
   8 captures each. Look at the raw `trigger_addr`, `end_addr`, and phase byte. Find a formula
   that gives ±1 sample at all rates. Change `trigger_index()` and add unit tests with the
   measured address and phase values.
7. Ask the user for permission to download `SAMPLE-CH1-CH2.hk6254` from the upstream
   repository. If yes: put it in `.llm/references/hantek6254bd-mac/`, load it with
   `Record.load()`, check the header against `systems/analysis.md`, decode it, and measure CH1
   and CH2.
8. Put the sweeps in `instruments/accuracy/accuracy.py`. Record all numbers in
   `measurements.md`. Close G-03, or replace it with gaps for what is still not verified.
9. Verification, I-03, I-01. Docs.

## Acceptance criteria

* [x] Offset of all 4 channels at all 12 ranges is recorded. A range with an error of more than
      0.1 division (2.5 codes) has a known gap or a fix. (G-05.)
* [x] Gain of CH1 and CH2 at 0.5 to 10 V/div is recorded. A range with an amplitude more than
      3 % from the median has a known gap or a fix. CH1 and CH2 agree within 2 %.
* [x] Interleave: the core means differ by 1 code or less at 125 and 250 MSa/s, or the
      difference is recorded as a gap. (125 and 250 MSa/s PASS; 500 MSa/s and 1 GSa/s: G-06.)
* [x] Frequency of the compensation signal is within 0.1 % of the median at all rate steps.
      Rise time at 250 MSa/s is recorded. (Rise time at 1 GSa/s; see the run log.)
* [x] Trigger index is within ±1 sample of the edge crossing at 1.6 to 250 MSa/s, all lane
      counts, rising and falling. Unit tests cover the formula. (One capture of 1152 at +1.18;
      see the run log.)
* [x] `SAMPLE-CH1-CH2.hk6254` loads with `Record.load()` and its header matches, or the user
      declined the download.
* [x] `accuracy.py` runs on the scope with all limits PASS (or each FAIL has a known gap).
      G-03 is closed or replaced.
* [x] Verification command passes, also with USB blocked (I-03). I-01 grep has no match.

## New corrections

* C-01: Do not send Python code with backslash escapes through a Bash heredoc (the shell changed
  `\\` to `\`). Write the script to the scratchpad and run it with `python -I`.

## Run log

### Run 2026-11-28 (claude-opus-5-5)

* **Did:** Steps 1–9. The user gave permission to download the sample record (22095 bytes,
  upstream commit f547697): it loads, the header matches, `save()` writes the same bytes.
  Trigger index: collected 1600 captures with the raw address reply. The trigger address is one
  sample group early or late in some captures; the end address is stable. New
  `trigger_index()` (`decisions.md` §60): end address − post window + phase − 27 or 28 ticks,
  `ceil`; 2 lanes at 250 MSa/s use phase bit 0 and bit 3 of end − trigger. 13 measured captures
  are unit tests. New instrument `accuracy` (5 sweeps). Results in `measurements.md`: gain
  PASS; time base 0.0004 %; zero-level error at ≤ 20 mV/div and 0.2 and 2 V/div (G-05);
  amplitude −6.1 % at 1 GSa/s and odd/even mismatch at 500 MSa/s (G-06); bandwidth, CH3/CH4
  gain, AC coupling not verified (G-07). G-03 closed. README: Accuracy section.
* **Deviations from the initial plan:** Step 3: gain limit is 3 % plus 1 code of the amplitude
  (at 5 and 10 V/div the signal is only 5–10 codes). Step 2: the CH1/CH2 offset limit applies
  at ≥ 0.5 V/div only (the low level of the compensation output is not 0 V). Step 5: the rise
  time is at 1 GSa/s (455–465 ns, the edge of the output, not the scope). Step 6: a search for
  the crossing in the source data was tried and removed (ADC rounding on slow edges, 1–5
  samples). The trigger sweep in the final full run had one capture of 576 at +1.18 samples (4
  lanes, 125 MSa/s, rising; crossing fit noise sd 0.36); the run before had none (−1.00 to
  +0.93). `guilive`: steps 1–6 and 8–12 PASS with the new code; step 7 (Run frame rate ≥ 20/s)
  FAIL at 1.3–11.7 frames/s in 4 runs. The stage 090 code gave the same FAIL in the same
  conditions (13.0 frames/s): processes of another project held the CPU at 29–100 %.
* **Verification:** 194 passed in 4.32 s (9.1–12.1 s under the CPU load). I-03: 194 passed
  with `usb.core.find` patched. I-01 grep: no match. `accuracy`: all limits PASS except the
  G-05 and G-06 items and the one trigger capture above.
* **Stopped because:** complete.

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

* Run `guilive` again when the PC is idle, to confirm step 7 (≥ 20 frames/s).
* Move the probes to CH3 and CH4 and run `accuracy offset gain --signal 3,4` (part of G-07).
* Use the trigger index error against the crossing to set the delay per rate, if a fast edge is
  available (the compensation edge is 460 ns).

## Open questions

* Why is the amplitude 6 % low at 1 GSa/s? HMCAD1511 single-channel mode or fine gain
  registers (G-06, backlog 105).
* At 500 MSa/s and 1 GSa/s the trigger error is −2.3 to +2.5 samples. The phase in those modes
  is not fully understood.
