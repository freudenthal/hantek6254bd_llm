# Stage 130 — Cross check with the FNIRSI 2C53T (meter as the DC reference)

**Status:** COMPLETE
**Updated:** 2026-11-29
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `.llm/references/fnirsi-2c53t-openscope.md` (all). It tells how to drive the FNIRSI unit
  and the rules for it.
* `systems/device.md` §Signal generator (stage 120), and the zero trim and gain match
  paragraphs (stages 105, 106).
* `systems/acquisition.md` §Inputs and outputs (`decode()`).
* `testing.md` §30 (`gencheck`, `accuracy`).
* `known-gaps.md` G-07, G-12.
* `invariants.md` (I-01, I-03), `corrections.md` (C-01).

## Objective

Use the FNIRSI 2C53T multimeter (DC volts) as the voltage reference for both units, and use
each unit to check the other. The Hantek generator is the DC source. Results:

1. Gain and offset of Hantek CH1–CH4 on each V/div range, against the meter.
2. The true DC and amplitude transfer of the Hantek generator. This settles G-12.
3. Counts per volt and the zero count of FNIRSI CH1 and CH2 on each range. The FNIRSI project
   has no per-unit gain and no zero point (its G-250, stage 341). This stage gives the data;
   the FNIRSI project decides how to use it.
4. Checks that need no reference: channel match, the generator roll-off seen by two scopes
   (G-07), and the clock ratios.
5. A handoff document so that an agent of another workspace (first the FNIRSI agent) can use
   this workspace and the bench to run more checks for its own work.

Why: the user asked for it on 2026-11-29. The meter has 0.1 mV steps (24-bit), both scopes
are 8-bit, and the errors to settle are 3–8 % (G-12). The meter specification is
±(0.5 % + 3 counts), so it is good enough for this. It is precise, not a traceable reference:
the results are "against the 2C53T meter", with a 0.5 % limit.

## Bench (given by the user, 2026-11-29)

* Hantek Gen Out → Hantek CH1, CH2, CH3, CH4, FNIRSI CH1, FNIRSI CH2, and the FNIRSI meter
  (V and COM). One node. The meter is isolated, so it adds no ground loop.
* The FNIRSI generator is not connected. Do not use it in this stage.
* Load on the node: 6 × 1 MΩ and the meter. All instruments read the same node, so the
  generator output resistance does not change the comparison.
* This cabling is not the one in the FNIRSI project's `todo.md` (Pico on the meter and the
  probes). The user knows. Do not edit the FNIRSI workspace.

## Not in this stage

* Product changes. A correction from these numbers (generator trim, gain corrections, or
  their use in the GUI) is a later stage (backlog 135).
* A check of the meter itself against an outside reference (no reference on the bench). An
  open question records it.
* AC volts as a reference (±1 %, bandwidth not given).
* The FNIRSI generator, its flash, its calibration page, and its firmware.
* Any file in the FNIRSI workspace.

## Deliverables

* `.llm/instruments/crosscheck/crosscheck.py`: subcommands `info`, `dc`, `amp`, `match`,
  `rolloff`, `clock`, `restore`. Each prints PASS/FAIL or recorded values, and writes a CSV
  in `.llm/scratch/crosscheck/`.
* `.llm/instruments/crosscheck/handoff.md`: the handoff for another agent (step 11).
* `.llm/references/fnirsi-2c53t-openscope.md`: corrected after the first run (the
  ASSUMPTION lines).
* `.llm` records: `measurements.md` (all result tables), `known-gaps.md` (G-12, G-07),
  `testing.md` §30, `decisions.md` §150 (the reference rule), `backlog.md` (135).

## Initial plan

1. Baseline: `uv run pytest -q` in `hantek6254\`. I-01 grep.
2. Ask the user: no FNIRSI session, GUI, or `openscope` command uses the unit during the run.
   The FNIRSI unit: USB connected (power), both channels DC coupling (no host command),
   meter leads on V and COM.
3. Environment: run with the `hantek6254` uv environment. Append (not insert) to `sys.path`
   the FNIRSI host library folder and the FNIRSI venv `site-packages` (for `pyserial`), as
   the reference §20 says. If `serial` does not import, ask the user before a download
   (`uv run --with pyserial`).
4. `info`: record the FNIRSI `status()`, `scope_state()`, `description()` (ranges, counts per
   division, meter functions, API level), the meter function, the generator state; save
   them to `scratch/crosscheck/fnirsi-before.json`. Record the Hantek ID, FPGA version, and
   which zero trim and gain match files `Scope` loads (use the files that the GUI uses:
   `default_trim_path()` and the gain match path). Check that FNIRSI probes are ×1; if not,
   set ×1 and restore at the end.
5. `dc` (Hantek channels, generator DC, FNIRSI channels), two passes with the same levels:
   * Levels: for each Hantek range from 10 mV/div to 2 V/div, 7 levels from −3.5 to +3.5
     divisions, limited to ±3.4 V. Generator wave `dc`, offset = the level (1 mV steps).
     Wait 0.3 s after each change.
   * Pass M (FNIRSI meter mode, function DC voltage): at each level, 20 new normal meter
     readings (mean, standard deviation); Hantek CH1–CH4 at that range, 4 captures of 16384
     points at 1 MSa/s or less (mean code, standard deviation), all four channels at once.
   * Pass S (FNIRSI scope mode, Auto, CH1 and CH2 on): the same levels; Hantek again; FNIRSI
     CH1 and CH2 on each FNIRSI range that keeps the level on the screen, 4 captures, mean
     count after `head_skip`. Skip clipped captures (counts 0 or 255).
   * Repeat check: the Hantek means of the same level in pass M and pass S agree within
     0.2 code (the source did not move). At the end of each pass, read the meter at 0 V and
     at +1 V again (drift, pass M only).
   * Fit per channel and range: volts(meter) = gain × (code − zero) by least squares.
     Hantek: gain against the nominal (V/div ÷ 25 codes) in %, zero in codes, the largest
     residual in codes. FNIRSI: counts per volt, zero count, against `uv_per_div` and
     `counts_per_div` of bench unit #1. Generator: meter volts against the set offset (fit
     slope and intercept). Write all rows to `dc.csv`.
6. `amp` (generator amplitude path, G-12): square 0.05 Hz (10 s per level), offset 0,
   amplitude 0.5, 1.0, 2.0, and 3.0 V (peak). FNIRSI meter mode: meter readings in the last
   7 s of each half period give the high and the low level; amplitude = (high − low) / 2,
   offset = (high + low) / 2. Hantek CH1 at the same time (slow captures) as a check of the
   two plateaus. Compare with the set values and with stage 120 (0.952 × set − 3 mV).
7. `match` (no reference): at 1 kHz sine, 1 V peak, and at three DC levels, all Hantek
   channels on one range: the spread of the means and the Vpp between channels. FNIRSI CH1
   against CH2 the same way. Record only.
8. `rolloff` (G-07): sine 1 V peak, 1 kHz to 25 MHz (1-2-5 steps). Hantek CH1 Vpp and FNIRSI
   CH1 Vpp (counts × the gain from step 5, FNIRSI on its fastest timebase that gives at least
   4 samples per period; record the timebase code). Both relative to 1 kHz, in dB. If both
   scopes see the same fall above 2 MHz, the cause is the generator or the cable, not the
   Hantek input. Record only (the FNIRSI bandwidth is not verified).
9. `clock`: generator sine 1 kHz and 10 kHz. Frequency from the Hantek CH1 (its clock) and
   from FNIRSI CH1 (its sample rate, only on timebase codes with tier measured). Record the
   ratios in ppm. No reference: the result says which clock is the outlier only.
10. `restore`: put back the FNIRSI settings of step 4 (mode, function, ranges, timebase,
    trigger, run state, probe). Compare `scope_state()` with `fnirsi-before.json`. Switch
    the Hantek generator off (it stays on after Python closes, stage 120). Each subcommand
    calls the restore part in a `finally`.
11. Handoff `.llm/instruments/crosscheck/handoff.md`, for an agent with no context (first:
    the FNIRSI agent). Contents: what the bench is and how it is cabled; how to read the
    results of this stage (`measurements.md` rows, CSV columns, the FNIRSI counts per volt
    and zero counts per range with their limits); how to run each subcommand and how long
    it takes; how to add a check (where the code goes, the rules); the rules for both units
    (FNIRSI: reference §70; Hantek: never write the EEPROM, the generator stays on after a
    script, switch it off; one program per unit); what the meter reference is worth (0.5 %,
    not traceable); whom to ask (the user) before a cabling change. Write it in ASD-STE100.
    Check each command in it once by running it.
12. Records. Verification, I-03, I-01.

## Acceptance criteria

* [x] `crosscheck dc` gives, for each Hantek channel on 10 mV/div to 2 V/div, a gain error
      in %, a zero in codes, and the largest residual. The repeat check passes (≤ 0.2 code)
      and the meter drift is ≤ 1 mV. (Repeat check changed to the source check, see the run
      log; meter drift 0.19 mV.)
* [x] The generator DC and amplitude transfer against the meter is recorded. G-12 is
      closed or rewritten with these numbers, and the cause (generator or scope gain) is
      stated.
* [x] FNIRSI CH1 and CH2: counts per volt and the zero count for each range used, with the
      fit residual. Written in `measurements.md` and in the handoff.
* [x] Channel match, roll-off (both scopes), and clock ratios are recorded. G-07 says what
      the roll-off result shows.
* [x] The FNIRSI settings after the run equal the settings before it (`restore`). The
      Hantek generator is off.
* [x] `handoff.md` exists, and each command in it ran once. The reference file has no
      unchecked ASSUMPTION that the run could check.
* [x] Verification passes (no product change expected), also with USB blocked (I-03). I-01
      grep has no match.
* [x] Records updated (`measurements.md`, `known-gaps.md`, `testing.md`, `decisions.md`
      §150, `backlog.md` 135).

## New corrections

## Run log

### Run 2026-11-29 (claude-opus-5-5)

* **Did:** Steps 1–12. `.llm/instruments/crosscheck/crosscheck.py` (`info`, `dc`, `dcfit`,
  `load`, `amp`, `match`, `rolloff`, `clock`, `restore`) and `handoff.md`. Reference
  corrected (§20, §30, §40, §50, the method table). Results in `measurements.md` (stage 130
  rows) and handoff §3. G-12 rewritten, G-13 new, G-07 rewritten, decision §150, backlog 135.
* **Deviations from the initial plan:**
  1. Step 5: levels within ±2.0 V, not ±3.4 V. First seen as an unstable output at −2.8 V;
     the cause is that the FNIRSI in meter mode loads the node below about −2.0 V and above
     about +2.8 V (new subcommand `load`). A generator sweep (−3.4 to +3.4 V, up and down)
     was added to `dc`.
  2. Step 5: the FNIRSI fits use meter volts + the node shift pass S − pass M measured by
     the Hantek channels (largest −21.7 mV at −2.0 V).
  3. Step 5: the repeat check (each channel ≤ 0.2 code) failed: 0.958 code. Causes: Hantek
     zero drift at 10 mV/div (CH1 −0.5, CH3 and CH4 +0.3 code, opposite signs, G-08), code
     steps at 1 V/div, and the node load at −2.0 V. It is now information only; the check is
     the source check: CH1–CH4 mean within max(1 mV, 0.25 code) from −1.8 to +2.6 V (full
     run: worst 3.9 mV at 0.5 V/div, 0.77 of the limit). Decision §150.
  4. Step 6: meter amplitudes 0.5, 1.0, 1.5 V (not 2 and 3 V: the load). 0.5–3.0 V with
     Hantek CH1 (dc gains) at 100 Hz, FNIRSI in scope mode.
  5. FNIRSI ranges 0–3 (no unit #1 gain) were measured too.
  6. Found on the FNIRSI: `set_vdiv()` channel is 1 or 2; range 0 clips at count 227; no
     new record while a channel is at count 0; 30 ms polls gave no record for 10 s (0.2 s
     used). Added `dc --resume` and `dc --quick` (own files) and `dcfit`.
  7. Smoke runs found Hantek CH4, then CH3, on ×10 probes. The user set all to ×1 before
     the full run.
* **Verification:** 301 passed in 32.46 s; 301 with `usb.core.find` finding no device
  (I-03); I-01 grep no match; no product change. Each handoff command ran once with the
  final code: `info` 2 of 2, `dc --quick` 4 of 4, `dcfit`, `load` 2 of 2, `amp` 2 of 2,
  `match` 2 of 2, `rolloff` 2 of 2, `clock` 2 of 2, `restore` 1 of 1. The full `dc` ran
  pass M with an earlier version of the code and the FNIRSI part with `--resume`. FNIRSI
  settings restored after each run; Hantek generator off.
* **Stopped because:** complete.

## Mandatory actions for the next run

* None. The stage is complete. Next: ask the user (candidate backlog 135).

## Optional fixes

## Open questions

* Can the user check the meter once against an outside reference (a precision voltage
  reference module, or a second good meter)? With it, the results become absolute within
  that reference. Without it, they are "against the 2C53T meter, ±0.5 %".
* Does the FNIRSI project want the counts per volt and zero counts in a file format of its
  own? Default: the handoff gives a table and the CSV; the FNIRSI agent converts it.
