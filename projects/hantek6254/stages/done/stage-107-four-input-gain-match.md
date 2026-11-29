# Stage 107 — Gain match for 4 ADC inputs

**Status:** COMPLETE
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `known-gaps.md` (G-09).
* `decisions.md` §90 (gain match).
* `measurements.md` (stage 106 rows).
* `systems/device.md` (stage 106 parts).
* `references/hantek-sdk.md` §30, §40 (cmd `0x1E`, `0x55`, fine gain, branch maps).
* `testing.md` (instrument `accuracy`).
* `specifications.md` §20.

## Objective

Remove the G-09 residual. With 4 ADC inputs (all rates up to 250 MSa/s), the product puts the
enabled channels on inputs 1, 2, 3, 4 in order. A channel on input 2 reads +0.6 to +0.8 %
against the same channel on input 1, and at 250 MSa/s odd and even samples differ by 0.4–0.5
code. Inputs 3 and 4 are not measured. With 1 and 2 ADC inputs the branch codes are shared by
all channels, and CH4 alone at 500 MSa/s keeps a core spread of 0.59 code.

Measure a fine gain code for each branch with 4 ADC inputs, with input 1 as the reference, and
branch codes for each channel with 1 and 2 ADC inputs. Add them to the gain match file.

## Not in this stage

* The absolute gain of input 1 with 4 ADC inputs (stays as stage 100 and 106 verified it).
* The zero (offset) of each ADC input. Record it if the experiments show it, do not correct it.
* A GUI menu for the calibration (command line option `--gain-cal` only).
* Bandwidth, AC coupling (G-07). Zero drift (G-08).

## Deliverables

* `src/hantek6254/device/calibration.py`: 4-input branch map; `GainMatch` with 4-input branch
  codes and branch codes for each channel (1 and 2 ADC inputs); file version 3 that also loads
  version 2.
* `src/hantek6254/device/scope.py`: `calibrate_gain()` measures the 4-input codes first (the
  references of the 1- and 2-input fit use them); `apply()` writes the 4-input codes and the
  codes of the enabled channels.
* Tests in `tests/test_calibration.py`, `tests/test_scope.py`.
* `accuracy`: a sweep `inputs` (the same channel on each ADC input position) and the 4-input
  case of `interleave`. Docs.

## Initial plan

1. Baseline: `uv run pytest -q`. The probes (×1) stay on CH3 and CH4 at the compensation
   output. The channel set selects the input position: CH3 alone = input 1; CH3 + CH4 = CH4 on
   input 2; CH1, CH3, CH4 = CH3 on 2, CH4 on 3; all four = CH3 on 3, CH4 on 4.
2. Experiment J: 4-input branch map. Set fine gain +63 on one branch at a time and measure the
   phase amplitudes (dither) of CH3 and CH4 at each input position at 250 MSa/s and 25 MSa/s.
   Find which branches sample each input, the sample phase of each branch at 250 MSa/s, and
   which branch (or mean) the rates ≤ 125 MSa/s show.
3. Experiment K: input gain. Amplitude of CH3 and CH4 at each input position at 25 and
   250 MSa/s, 0.5 and 1 V/div (ADC coarse gain 2 and 0), two runs. Decide the model: is the
   input error the same for both channels and both coarse gains? Does it fit in the fine gain
   range (−0.77 to +0.85 %) with the odd/even correction? If not, record the limit and choose
   (for example, a small common shift of all inputs).
4. Experiment L: per-channel branch codes with 1 and 2 ADC inputs. Fit the codes on CH3 alone
   and CH4 alone and compare with the shared codes (CH4 core spread 0.59 at 500 MSa/s).
5. Implement the model (deliverables). Channels without own codes use the shared codes. A
   version 2 file loads with no 4-input codes. Unit tests.
6. Hardware: `hantek6254 --gain-cal` with the probes on CH3, CH4. Then `accuracy inputs
   interleave amplitude gain --signal 3,4` with the match. If the user moves the probes to
   CH1, CH2, run both again for those channels.
7. Verification, I-03, I-01. Docs.

## Acceptance criteria

* [x] The 4-input branch map (branches of each input, phase at 250 MSa/s, branch shown at
      ≤ 125 MSa/s) is measured and recorded. (`references/hantek-sdk.md` §40.)
* [x] With the match, 4 ADC inputs: a channel on input 2, 3, or 4 reads within 0.25 % of the
      same channel on input 1 at 25 and 250 MSa/s, 0.5 and 1 V/div (`accuracy inputs`, CH3 and
      CH4), or the limit and its cause are recorded. (−0.17 to +0.06 %.)
* [x] With the match, 4 ADC inputs at 250 MSa/s: core spread ≤ 0.2 code (`accuracy
      interleave`). (0.05–0.10; `inputs` ≤ 0.16.)
* [x] Branch codes for each measured channel with 1 and 2 ADC inputs: core spread at 500 MSa/s
      ≤ 0.5 code on CH3 and CH4. (Per-channel codes not needed: shared codes after the route
      fix, 0.11–0.21. See run log.)
* [x] Two channels at 500 MSa/s: the second channel within 0.5 % of the pair's own 25 MSa/s
      value (`accuracy amplitude`). (CH4 −0.04 %, −0.18 %.)
* [x] A version 2 match file loads and works as in stage 106. Without a match file the
      behaviour is the same as stage 106. (Except the intended route changes: power-down,
      `0x33`, fine gain writes after each route, unused channel in lane 4.)
* [x] Unit tests cover the new file content, the fallback, and the 4-input calibration with a
      model. Verification command passes, also with USB blocked (I-03). I-01 grep has no match.
* [x] Docs updated. G-09 closed or narrowed. (Closed; CH1, CH2 not checked: G-10.)

## New corrections

* C-02: after a change to the ADC write sequence, measure that each gain register still acts
  before a calibration (appended to `corrections.md`).

## Run log

### Run 2026-11-28 (claude-opus-5-5)

* **Did:** Steps 1–7. The user moved the probes from CH1, CH2 to CH3, CH4 (×1). Experiments J
  (4-input branch map), K (input gain, two runs, 0.5 and 1 V/div, several channel sets), J2/J3
  (3-channel lane), L/L2/L3 (per-channel codes, repeat of the 500 MSa/s spread, two route
  states), M/M2 (power-down route), N (fine gain after the power-down), T (trigger, old and
  new route). Product: `lane_order()`, power-down route with `0x33` and `0x55` after it,
  `GainMatch.inputs` and `codes(4, channels)`, file version 3, `_scan_signals()`,
  `_match_inputs()`, merge replaces branch codes. `accuracy`: sweep `inputs`, 250 MSa/s
  interleave limit 0.2, trigger sweep on the first `--signal` channel with a 3-channel case.
  The user's match file now has CH3, CH4 4-input codes and new 1-, 2-input branch codes
  (backup of the version 2 file in the scratchpad).
* **Deviations from the initial plan:** Step 3: the input error depends on the channel (up to
  0.3 %), so the codes are per (channel, input), not per input. Found and fixed two route
  defects that the plan did not name: the repeat of the last channel in lane 4 (CH3 +1 %) and
  the missing ADC power-down (two 2-input states). Step 4: per-channel 1-, 2-input codes
  dropped: the spread changes came from the route state; the codes of CH3 and CH4 differ by
  ≤ 8 steps. The mean of runs in `merge()` was removed for the same reason. Step 6: the first
  `--gain-cal` saved codes at the limit (the power-down cleared `0x33`); fixed and run again
  (C-02). The trigger sweep used CH1 as the source (open input): changed to the `--signal`
  channel.
* **Verification:** 239 passed in 5.95 s. I-03: 239 passed with `usb.core.find` patched. I-01
  grep: no match. `accuracy inputs interleave amplitude gain --signal 3,4`: all PASS.
  `accuracy trigger --signal 3,4`: FAIL 3 (+1.04 to +1.07 samples, rising; the old route
  gives the same: G-10).
* **Stopped because:** complete.

### Run 2026-11-28 (claude-opus-5-5), optional fix

* **Did:** The user moved the probes to CH1, CH2 (×1). `hantek6254 --gain-cal`, then
  `accuracy inputs interleave amplitude gain trigger --signal 1,2`.
* **Deviations from the initial plan:** none (optional fix of run 1).
* **Verification:** all PASS. G-10 closed; the CH3 trigger tail is now G-11. The 1- and
  2-input branch codes of this run are within 8 steps of the CH3, CH4 run.
* **Stopped because:** complete.

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

* Done in run 2: probes on CH1, CH2, `--gain-cal` and `accuracy` (G-10 closed).
* Run `hantek6254 --zero-cal` again (zero drift, G-08).

## Open questions
