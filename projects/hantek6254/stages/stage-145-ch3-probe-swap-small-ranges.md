# Stage 145 — CH3 probe swap and the smallest ranges

**Status:** NOT STARTED
**Updated:** 2026-11-29
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `todo.md`, `corrections.md` (C-01 to C-04).
* `known-gaps.md` G-14, G-15, G-08.
* `decisions.md` §80 Zero trim with the offset DAC, §150 The FNIRSI meter is the DC
  reference, §160 Volts correction.
* `measurements/stages-110-on.md`, the stage 135 rows, and the stage 130 row "Hantek gain
  against the meter".
* `stages/done/stage-135-volts-correction.md` **Run log** deviations 1 and 4.
* `.llm/instruments/crosscheck/handoff.md` §2, §4, §6, and `gain.py` (all: this stage
  edits it).
* Product: `device/timing.py` (`RANGES`, `GAINS`), `device/scope.py` (`gain_register()`),
  `gui/app.py` (`zero_calibration()`). `.llm/instruments/accuracy/accuracy.py` docstring
  (`zero`, `--open`, `--trim`).

## Objective

Close or narrow G-14 and G-15 on the bench, then write `volts-cal.json` again.

* G-14: Hantek CH3 read 1/1.1 to 1/10 of the other channels at ≤ 1 V/div (stage 135, runs
  1–3). Swap the CH3 probe with the CH1 probe. The fault follows the probe or stays on CH3.
* G-15: 2 mV/div reads 13–14 % low and 5 mV/div 6 % low (raw factors 1.145–1.163 and
  1.057–1.066). The factors repeat only to about ±2 %. All channels read −5.5 mV at 0 V on
  2 mV–0.1 V/div. Find the cause of the offset, and measure repeatable 2 and 5 mV/div
  factors with levels centred on the offset.
* Hypothesis to test: the coarse gain code of 2 mV/div (`timing.py` `GAINS`: 13) is not at
  its nominal gain. ASSUMPTION: in the HMCAD1511 table, codes 11, 12, 13 are 25×, 32×, 50×
  and code 7 is 10×; not checked against the data sheet. 5 mV/div (code 10, 20×) reads like
  10 mV/div (stage 130: +5.3 to +5.8 %); only 2 mV/div has the extra 8–10 %.

## Not in this stage

* A product change for the small ranges (for example another coarse code). If the
  hypothesis holds, write a backlog row.
* The clip flag at stream gain not 1024 (G-19, backlog 250) and the trigger error at
  500 MSa/s and 1 GSa/s (G-20). The planner added those rows; do not add them again.
* The zero drift between runs at 2–10 mV/div (G-08). This stage makes one fresh trim only.
* The generator trim (stage 140). Keep its `generator` key in the re-export.
* Any EEPROM write.

## Deliverables

* Files counted (2): `gain.py`, `handoff.md`.
* Instrument `.llm/instruments/crosscheck/gain.py`:
  * `gaincheck --small`: ranges 2, 5, and 10 mV/div (10 mV/div is the reference), set 1234.
    The centre of the levels is the measured offset: a first capture at node 0 V gives the
    Hantek volts, and the levels are centre ± 3.5 div. Order: 7 levels up, then the same 7
    down. The CSV has a `direction` column.
  * `gaincheck --coarse C`: at 2 mV/div send coarse gain code C, not 13. The instrument
    replaces `hantek6254.device.scope.GAINS` for the session only. No product change. A run
    with `--coarse` refuses `--keep`.
  * `--keep` with `--small` copies the run to `data/gaincheck-small-run<N>.csv` (points to
    `data/raw/gaincheck-small-points-run<N>.csv`).
  * `export`: 2 and 5 mV/div from the mean of `data/gaincheck-small-run*.csv` when one exists;
    else from the runs, as now. `export --exclude N` leaves out the 2 and 5 mV/div factors
    of channel N only. `reference` names the input set, for example "0.01–10 V/div: stage 130
    dc and gaincheck-run1..3; 2, 5 mV/div: gaincheck-small-run1..3 (CH3 left out), DATE".
* `handoff.md`: §3 the new results (G-14, G-15, offset cause); §4 the new options.
* Records (not counted): `known-gaps.md` (G-14, G-15), `measurements/stages-110-on.md`,
  `testing.md` §30 and §40, `todo.md`, `backlog.md` (if the hypothesis holds).

## Initial plan

1. Boot. Check in `todo.md` that stages 138 and 140 are COMPLETE; if not, stop and ask the
   user. Baseline `uv run pytest -q` in `hantek6254\`.
2. The `gain.py` changes. Offline `export` check (stage 138 method: venv python, temporary
   `LOCALAPPDATA` with a copy of `gain-match.json`): with no `gaincheck-small-run*.csv`,
   `VoltsCal.load()` gives the same `factors`, `device`, and `generator` as the current file.
3. Zero trim. Ask the user: scope powered for 15 min or more, all four Hantek inputs
   disconnected (open), the hantek6254 GUI closed. Copy
   `%LOCALAPPDATA%\hantek6254\zero-trim.json` to `.llm/scratch/stage-145/` (the product makes
   no backup). Run `uv run hantek6254 --zero-cal` in `hantek6254\`. Then `accuracy.py zero
   --open --trim %LOCALAPPDATA%\hantek6254\zero-trim.json`. No FNIRSI call in steps 3–4.
4. Offset cause, Hantek side. Ask the user before each change. (a) CH2 BNC shorted, no probe.
   (b) CH2 probe on, tip on its own ground clip, off the node. For each: `accuracy.py zero
   --open --trim ...`; read the CH2 column at 2 mV–0.1 V/div (the other columns do not
   count). ASSUMPTION: the user has a BNC short.
5. Ask the user: stage 130 cabling (CH1–CH4 on the Gen Out node, the meter on the node), no
   FNIRSI program on the serial port. Run `gaincheck` once (not kept): the node offset
   (`zero_v`) at each range after the new trim, and the CH3 state.
6. G-14. Ask the user: swap the CH3 and CH1 probes; both stay on the node. Run `gaincheck`
   2 times or more (not kept; up to 4 runs in 30 min). Per run, record the CH3/CH1 raw
   factor ratio at each range ≤ 1 V/div. A fault in the CH1 column follows the probe; a
   fault in the CH3 column stays on the scope.
7. Ask the user: probes back, or a good probe on CH3. CH3 is in the next runs only on a probe
   found good. G-15: `gaincheck --small --keep` 3 times (`--exclude 3` if CH3 is not on a
   good probe). Then `gaincheck --small --coarse 12` and `--coarse 11` (not kept).
8. `export` from `data/` (`--exclude 3` if G-14 is not closed). Then one `gaincheck --small`
   with the new file (not kept). Each `crosscheck` run ends with `restore`; check its PASS
   line.
9. Records. `git -C .llm status --porcelain` shows only intended files. Commit `.llm` by
   file. Do not push.

## Acceptance criteria

* [ ] Fresh `--zero-cal` after 15 min or more with all inputs open; `accuracy zero --open
      --trim` gives the open-input codes at 2–10 mV/div (limit 2.5 codes); a dated row in
      `measurements/stages-110-on.md`.
* [ ] G-14: 2 or more swapped `gaincheck` runs; CH3/CH1 ratios per range ≤ 1 V/div recorded.
      G-14 says "follows the probe", "stays on CH3", or "not reproduced in N runs, M min"
      (then it stays open). No swapped run is in `data/` (`git -C .llm ls-files
      instruments/crosscheck/data`).
* [ ] Offset: the CH2 offset with the BNC shorted, with the probe tip on its ground, and the
      node `zero_v` at 2 mV–0.1 V/div are in `measurements`. G-15 names the cause, or the
      causes that stay, with these numbers.
* [ ] `gaincheck --small`, `--coarse`, `--keep` (small runs), and `export --exclude` work as
      in **Deliverables**; the step 2 offline `export` check passes.
* [ ] G-15: 3 kept small runs. Per channel, each raw factor is within ±1 % (5 mV/div) and
      ±2 % (2 mV/div) of the 3-run mean, or the measured spread is in G-15.
* [ ] Hypothesis: with `--coarse 12` and `11`, the 2 mV/div codes per volt divided by the
      10 mV/div codes per volt, against the nominal ratio of each code. G-15 says if code 13
      causes the 2 mV/div error (confirmed or not).
* [ ] Re-export: `reference` names the input set; CH3 has 2, 5 mV/div factors only if G-14 is
      closed; `generator` is the same as before. The check run with the new file: 2 and
      5 mV/div within ±1.5 % of the meter, or the error is in G-15. `restore` PASS after
      each run.
* [ ] `uv run pytest -q` gives the baseline count, with count and time. After the last run,
      `git -C .llm status --porcelain` shows no `__pycache__`, no untracked output, and no
      change to `data/fnirsi-before.json`.

## New corrections

## Run log

## Mandatory actions for the next run

* Do steps 1–9. The user does all cabling. Ask the user before each cabling change (steps 3,
  4a, 4b, 5, 6, 7). Ask the user before the first FNIRSI USB call (step 5): no FNIRSI GUI,
  `openscope` command, or FNIRSI agent on the serial port. The FNIRSI and Hantek rules of
  `handoff.md` §6 apply. Never write the Hantek EEPROM.
* Read the inputs from `.llm/instruments/crosscheck/data/` (stage 138). A run becomes an input
  only by `--keep`. Never keep a swapped run, a `--coarse` run, or a check run.
* Run the instruments with `python -I -B`. `accuracy.py` needs no FNIRSI.
* After the swap (step 6), the probe of CH1 is on CH3. Write in each row which probe is on
  which input.
* At 2 mV/div the old levels put the negative half off the screen (offset −5.5 mV). Use
  `--small`, not the plain run, for the G-15 factors.
* The new zero trim replaces the old one. Keep the scratch copy until the stage is COMPLETE.

## Optional fixes

* None.

## Open questions

* If a session runs long, split G-15 (steps 7–8) into a new stage, as `handbook.md` §3 says.
