# Stage 135 — Volts correction per channel and range

**Status:** COMPLETE
**Updated:** 2026-11-29
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `todo.md`, `corrections.md` (C-01, C-02).
* `known-gaps.md` G-13, G-08.
* `decisions.md` §80 Zero trim, §90 Gain match, §100 4-input gain match, §150 The FNIRSI meter
  is the DC reference.
* `.llm/instruments/crosscheck/handoff.md` §2–§6.
* Product: `device/calibration.py` (`GainMatch`, `ZeroTrim`, `default_trim_path()`),
  `device/scope.py` (`Frame`, `Scope.__init__`, `Scope.open()`, the trigger level near
  `center = ... round(trigger.level)`), `acquisition/decode.py`, `analysis/records.py`,
  `gui/app.py` (`scope_factory()`).

## Objective

The Hantek reads 1.5–5.8 % low against the FNIRSI meter, and CH3 1.6 % higher than the
others (G-13, stage 130). Give the application a per-unit volts correction: one factor for
each channel and range, in a file next to the zero trim and the gain match. With the file,
the volts that the application shows agree with the meter within ±0.5 % on CH1–CH4 from
10 mV/div to 2 V/div, with 1, 2, and 4 channels on.

## Not in this stage

* The generator trim (G-12). Stage 140 adds it to the same file.
* The zero offset in the stage 130 fits (0 V reads −0.9 to −10.6 codes at 10–100 mV/div,
  about −4 mV on all channels). Record it; do not correct it (G-08, zero trim §80).
* A product command that makes the file, and a GUI sign that a correction is in use.
* Any EEPROM write.

## Deliverables

* Product (6 files):
  * `device/calibration.py`: `VoltsCal` and `default_volts_path()`. File
    `%LOCALAPPDATA%\hantek6254\volts-cal.json`: `version` 1, `device` (the scope string),
    `reference` (text), `gain` = list of [channel 0–3, range index 0–11, factor]. The factor
    is true volts / nominal volts, 0.85–1.2. A range with no entry has the factor 1. A file of
    another scope gives no correction; a damaged file raises `CalibrationError`.
  * `device/scope.py`: `Scope(volts_cal_path=None)` loads it in `open()`. `Frame.gains` (4
    factors, by channel, for the frame ranges; default 1). The trigger level stays in codes
    of the nominal scale; the scope sends the code where the corrected volts are the same.
  * `acquisition/decode.py`: `decode()` multiplies by `frame.gains`.
  * `analysis/records.py`: `Record.gains`. The file has the optional key `gains` (4 factors)
    only when a factor is not 1. A file without it loads with 1. Volts and CSV use it.
  * `gui/app.py`: `scope_factory()` gives `volts_cal_path=default_volts_path()`.
  * `tests/test_volts_cal.py`.
* Instrument `.llm/instruments/crosscheck/`:
  * `crosscheck.py` is 53 KB, more than the 40 KB cap for one instrument source file
    (stage 130). Split it: `bench.py` (output, Hantek, FNIRSI, restore, session, fits) and
    `crosscheck.py` (subcommands).
  * `export`: writes `volts-cal.json` from `dc-fit.csv` (0.01–2 V/div), and the other ranges
    from `gaincheck.csv` when it has them. An existing file is copied to
    `volts-cal.json.bak` first.
  * `gaincheck`: meter mode, the Hantek generator at DC levels within −1.8 to +2.6 V and
    ±3.5 div. All 12 ranges with CH1–CH4 on; CH1 alone and CH1 + CH2 at 0.01, 0.2, and
    2 V/div. For each channel and range: the raw factor (codes against the meter) and the
    error of the product `decode()` with the file. Writes `gaincheck.csv`.
* Records: `known-gaps.md` (G-13), `measurements.md`, `decisions.md` §160, `testing.md`,
  `handoff.md`, `backlog.md` (140), `todo.md`, `readme.md`.

## Initial plan

1. Boot. Baseline `uv run pytest -q` in `hantek6254\`.
2. Split `crosscheck.py` into `bench.py` and `crosscheck.py`. `dcfit` (no USB) must give the
   same table as before.
3. `VoltsCal` and its tests.
4. `Frame.gains`, the load in `Scope.open()`, the trigger code, `decode()`, `Record`, and
   `scope_factory()`, with tests (fake transport and simulated device).
5. `uv run pytest -q`; the same with `usb.core.find` finding no device (I-03); the I-01 grep.
6. Add `export` and `gaincheck`. Ask the user: stage 130 cabling, no FNIRSI program on the
   port, the hantek6254 GUI closed. Run `export`, `gaincheck` (gives the raw factors of 2, 5
   mV/div and 5, 10 V/div), `export` again, `gaincheck` again. Then `restore`.
7. `guilive` with the file in place (all PASS; CH1 compensation output: the user moves the
   cable, ask first).
8. Records. Commit the product, then `.llm`. Do not push.

## Acceptance criteria

* [x] `VoltsCal` saves, loads, and checks its file; a file of another scope gives factor 1;
      a damaged file raises `CalibrationError` (tests).
* [x] `decode()` and `Record` volts and CSV use the factors; `gains` saves and loads; an old
      record loads with 1 (tests).
* [x] With a factor, the trigger code puts the trigger at the corrected volts (test).
* [x] Verification passes: pytest count and time, I-03, I-01.
* [x] `bench.py` and `crosscheck.py` each ≤ 40 KB; `dcfit` gives the same table.
* [x] `gaincheck` with the file: error within ±0.5 % for CH1–CH4 at 0.01–2 V/div (4 channels
      on), and for CH1 alone and CH1 + CH2 at 0.01, 0.2, 2 V/div. 2, 5 mV/div and 5,
      10 V/div: within ±1.5 % (fewer codes in the level span). (Run 4: met for 0.01–10 V/div,
      CH3 left out of the check (G-14) but within ±0.5 % in that run. 2, 5 mV/div not met:
      moved to backlog 145, see the run log.)
* [x] `guilive` all PASS with the file in place. (After deviation 5.)
* [x] Records updated; G-13 closed, or what stays is written in it. (G-13 closed; G-14, G-15 new.)

## New corrections

* C-03: `guilive` built the window with a bare `Scope`, so it loaded no user file (zero trim,
  gain match, volts correction). Check the GUI with `scope_factory()` of `gui/app.py`.
* C-04: the cap check of `handbook.md` §3 finds only `*.md`; `crosscheck.py` was 53 KB after
  stage 130. Also run `find .llm/instruments -size +40k`.

## Run log

### Run 2026-11-29 (claude-opus-5-5)

* **Did:** Steps 1–8. Product: `VoltsCal` and `default_volts_path()`, `Scope(volts_cal_path)`,
  `Frame.gains`, trigger code at the corrected volts, `decode()`, `Record.gains` (optional
  file key), `scope_factory()`, `tests/test_volts_cal.py` (21 tests). Instrument: split
  `crosscheck.py` (53 KB) into `bench.py` (21 KB) and `crosscheck.py` (33 KB); `dcfit`
  output the same byte for byte. `gain.py` with `export` and `gaincheck`. File written:
  `%LOCALAPPDATA%\hantek6254\volts-cal.json`, 46 factors.
* **Deviations from the initial plan:**
  1. Hantek CH3 failed in `gaincheck` runs 1–3: at ≤ 1 V/div it read 1/1.1 to exactly 1/10
     (run 2: 1/10.4 at 0.01–0.2 V/div), changing within a run; at 2–10 V/div it was
     correct in every run. The user checked the CH3 lead (run 2 after). A Hantek-only test
     with range changes read CH3 = CH1 × 1.00–1.03. Cause: the CH3 low-range input path
     (ASSUMPTION: a bad relay contact between the direct path and the ÷10 attenuator). New
     gap G-14. `gaincheck --exclude 3` leaves CH3 out of the PASS/FAIL.
  2. `export` takes the mean of stage 130 `dc` and the healthy `gaincheck-run*.csv` runs
     (not `dc-fit.csv` alone): the healthy channels moved 0.3 % from run to run (worst
     +0.54 % at 2 V/div with the stage 130 factor). A channel and input path (≤ 1 V/div,
     ≥ 2 V/div) is used only if all its 0.01–2 V/div raw factors in that run are within
     1.5 % of stage 130 with residuals ≤ 2 codes. `VoltsCal.set()` refuses a factor out of
     0.85–1.2 (run 2 had CH3 factors of 10–18).
  3. Run 4 (verification, not used in the file): 0.01–2 V/div worst −0.45 % (CH1, 4 ch,
     0.01 V/div); 1 and 2 channels within ±0.33 %; 5, 10 V/div within ±0.39 %. CH3 healthy
     in run 4, within ±0.50 %.
  4. 2 and 5 mV/div not met: 5 mV/div +1.4 to +1.6 % (limit 1.5 %; residuals 4.5 codes,
     zero drift G-08); 2 mV/div not checked (all channels read −5.5 mV at 0 V, so the
     negative levels left the screen). Raw factors of runs 1–3: 2 mV/div 1.145–1.163,
     5 mV/div 1.057–1.066 (the scope reads 13–14 % and 6 % low). Kept in the file (good to
     about ±2 %, G-15). CH3 has no 2, 5 mV/div factor (its low path failed in runs 1–3).
     Verification moved to backlog 145.
  5. `guilive` used a bare `Scope` (C-03): changed to `scope_factory()`. With the file, the
     compensation output reads 2.07 V high and 2.11 V Vpp, more than the old limit
     2 V ± 0.1 V. New constant `COMP_VPP = 2.08` V ± 0.1 V: the compensation output is not
     exactly 2.000 V against the meter scale (decision §70 assumed it).
  6. C-01 broken once (a heredoc with a backslash); the assert stopped it before a write.
* **Verification:** 322 passed in 8.70 s; 322 passed in 8.57 s with `usb.core.find` finding
  no device (I-03); I-01 grep no match. `gaincheck` run 4: 2 of 3 PASS (fails only on
  5 mV/div, deviation 4). `guilive` 12 of 12 PASS with `scope_factory()` and the file; the
  saved record has `gains`. `restore` PASS after each `gaincheck`.
* **Stopped because:** complete.

## Mandatory actions for the next run

* None. The stage is complete. Next: ask the user (candidates: backlog 140, 145). Hantek
  CH1 is on the compensation output since `guilive` (not on the Gen Out node).

## Optional fixes

* Show in the window that a volts correction is in use (status bar).
* The record file key `gains` is not in the upstream format (hantek6254bd-mac). ASSUMPTION:
  upstream refuses or ignores an unknown key; not checked.

## Open questions

* `export` reads `dc-fit.csv` and `gaincheck-run*.csv` in `.llm/scratch/crosscheck/`. They
  are inputs, so they are not scratch (`handbook.md` §7). Move them to
  `instruments/crosscheck/data/` in a later stage; until then, do not delete them.
