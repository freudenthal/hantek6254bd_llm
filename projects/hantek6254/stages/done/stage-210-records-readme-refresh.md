# Stage 210 — Records and README refresh

**Status:** COMPLETE
**Updated:** 2026-12-03
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `todo.md`, `corrections.md` (C-03, C-04).
* `known-gaps.md` (all rows: which gaps stages 140–200 closed or changed).
* `systems.md` (the index).
* Boot read: about 27 KB at the 2026-11-29 sizes. The six target files and the source
  stage files are large (the four systems files and `testing.md` are about 45 KB together).
  Do not read them at boot. Read each one only at the step that edits it (Initial plan).

## Objective

The systems documents, the check registry and the product README describe the code of
stages 060–135 (2026-11-29 review). Stages 140–200 change the code again. Write these
documents once, after the behaviour is settled, so that a model with no context and an end
user read the real behaviour.

Stale items found on 2026-11-29 (line numbers of that date):

* `systems/acquisition.md` (stage 060): line 20 "No gain correction"; line 30 `decode()`
  with no `Frame.gains` (decode.py 62 uses it); lines 33–35 `ScopeDevice` with no
  `set_generator` (interface.py 28 has it).
* `systems/analysis.md` line 39 "Keys: the upstream keys only". `records.py` 131–132
  writes `gains` when a factor is not 1, and `load()` accepts it (184–189).
* `systems/device.md` (stage 120): no `VoltsCal`, `default_volts_path` (calibration.py
  488, 553) or `test_volts_cal.py`; lines 148–149 give the old generator errors.
* `systems/gui.md` (stage 125): lines 24–26 have no `scope_factory`, `zero_calibration`,
  `gain_calibration` (app.py 27, 34, 52); line 122 "The values are not saved between runs".
* `testing.md`: line 26 `test_calibration.py` 7 tests (collect: 36), line 37
  `test_scope.py` 46 (60), line 29 `test_gui.py` 28 (30), line 25 `test_timing.py` 20
  (17); no `test_volts_cal.py` row (21). Header still 2026-11-28.
* `todo.md` Verification mixes stages 107–135 and keeps "Before:" history (lines 10–23).
* `README.md`: line 30 `git clone <repository URL>`; lines 176–177 "correct within the
  resolution (2.000 V at 1 V/div)" (stage 130: the scope reads 1.5–5.8 % low against the
  meter; the compensation output is about 2.08 V, stage 135); no `volts-cal.json`;
  lines 128–130 promise that hantek6254bd-mac opens our records (they can have `gains`);
  lines 265–267 generator "3–8 % low … no outside reference" (stage 130 used the meter,
  G-12).

## Not in this stage

* Any product code change. The product commit holds `README.md` only.
* `specifications.md`, the project `readme.md`, `invariants.md` I-02, `decisions.md` §70,
  the `handbook.md` cap command, the `.llm/readme.md` exit checklist (backlog 220).
* `instruments/crosscheck/handoff.md` and the instrument files.
* New measurements. Every number comes from a run log or a `measurements` shard.

## Deliverables

* Counted files (6):
  * `systems/acquisition.md`: `codes_to_volts(..., gain)`, `Frame.gains`, `decode()` with
    the gains (decision §160), `ScopeDevice.set_generator`,
    `SimulatedScope.set_generator`. Remove "No gain correction".
  * `systems/analysis.md`: records carry `gains` (4 factors) only when a factor is not 1;
    `load()` accepts it. Replace "the upstream keys only". ASSUMPTION: hantek6254bd-mac
    refuses a file with `gains` (its `Waveform(**data)` refuses unknown keys); not tested.
  * `systems/device.md`: `VoltsCal`, `default_volts_path` (stage 135); `GeneratorTrim` and
    the trimmed `set_generator()` (stage 140); `CalibrationFileError`, the atomic save, the
    shared load rules, the new `validate()` and `poll()` refusals (stage 150); `open()`
    raises `CalibrationFileError` for a damaged user file (stage 160); the modules
    `frontend.py`, `record.py`, `autocal.py` (stage 190); the generator errors after the
    trim (the stage 140 and stage 200 results); `tests/test_volts_cal.py`.
  * `systems/gui.md`: `scope_factory()`, `zero_calibration()`, `gain_calibration()`; a
    damaged file fails once with no retry (stage 160); the report box, the log events and
    the `Cal:` status label with the new `opened` signal (stage 170); `gui/state.py`,
    `window-state.json`, what it keeps, and no state file for a window with no state path
    (stage 180); the first-frame result (stage 200). Replace line 122.
  * `testing.md`: one row per test file with its count. New rows `test_volts_cal.py`,
    `test_state.py` and any other new test file. Merge the three `test_smoke.py` rows and
    the two `test_transport.py` rows. Make sure that the §40 run lines that stage 200 added
    are there (genpanel, `python -I -B`).
  * `hantek6254/README.md` (product):
    * Install: the clone URL that `git remote get-url GitHub` prints in `hantek6254\`
      (2026-11-29: `https://github.com/freudenthal/hantek6254bd_gui`). ASSUMPTION: users
      clone from this URL.
    * Accuracy: with and without `volts-cal.json`. With it: within ±0.5 % of the FNIRSI
      meter at 0.01–10 V/div (stage 135); 2 and 5 mV/div and the −5.5 mV offset as the
      stage 145 result. Without it: the scope reads 1.5–5.8 % low (stage 130). AC
      coupling and the first frame as the stage 200 result. Bandwidth: not measured.
    * New section "Volts correction": what `%LOCALAPPDATA%\hantek6254\volts-cal.json`
      does, that it belongs to one unit, and that the application has no command to make
      it.
    * Signal generator accuracy: the stage 140 result (with the trim) and the stage 200
      result (through the application).
    * Files: records saved with a volts correction have the extra key `gains`; the
      hantek6254bd-mac application can refuse them.
    * Window state (stage 180): the file, what it keeps, the output always off at start
      (decision §140), how to reset (close the application, delete the file).
    * Errors: the damaged-file message and what to do (stage 160); the status bar `Cal:`
      label (stage 170); the log is written at each start (stage 170).
* Records (not counted, as in stage 140): `todo.md` (Verification, one line per check),
  `systems.md` (the Device and GUI lines, Updated), `measurements` (the verification row).

## Initial plan

1. Boot. Baseline `uv run pytest -q` in `hantek6254\` (count and time). Make sure that every
   stage from 140 to 200 is `COMPLETE` or `DROPPED` in the `todo.md` table. If one is not,
   stop and ask the user.
2. Make `.llm/scratch/stage-210/`. Write `counts.py` there with the Write tool (C-01). It
   runs `uv run pytest --collect-only -q`, counts the node IDs per test file, reads the
   `testing.md` §20 rows (`tests/test_x.py` … `N tests.`), and prints file, collected,
   registry, and `OK` or `DIFF`. Run it with `python -I`. Save the output.
3. `systems/acquisition.md` and `systems/analysis.md`. Read first: `acquisition/decode.py`,
   `interface.py`, `simulated.py`, the `records.py` module text.
4. `systems/device.md`. Read first: the `device/*.py` module texts and public names; the
   Deliverables and Run log of `stages/done/` stage 140, 150, 160, 190 and 200.
5. `systems/gui.md`. Read first: `gui/app.py`, `worker.py`, `window.py`, `state.py`; the
   Deliverables and Run log of stage 160, 170, 180 and 200.
6. `testing.md` §20 from the `counts.py` output; §30 and §40 against the instrument
   changes in the stage 140–200 run logs. Run `counts.py` again: all `OK`.
7. `README.md`. Read first: the `measurements` shards for stages 130–200, `known-gaps.md`
   G-12, G-15 (or their closed rows), `decisions.md` §160 and the window-state section of
   stage 180.
8. `todo.md` Verification and `systems.md` index lines.
9. Checks: `find .llm -name '*.md' -size +40k`, `find .llm/instruments -size +40k` (C-04),
   the README greps, `uv run pytest -q`.
10. Records. Commit the product (`README.md` only), then `.llm`. Do not push.

## Acceptance criteria

* [x] `acquisition.md` names `Frame.gains`, `decode()` with the gains and
      `ScopeDevice.set_generator`; grep finds no "No gain correction". `analysis.md` says
      that records carry `gains` when a factor is not 1; grep finds no "upstream keys only".
* [x] `device.md` names `VoltsCal`, `default_volts_path`, `GeneratorTrim`,
      `CalibrationFileError`, the atomic save, `frontend.py`, `record.py`, `autocal.py` and
      `test_volts_cal.py` (one grep per name in the run log).
* [x] `gui.md` names `scope_factory`, `zero_calibration`, `gain_calibration`, `state.py`,
      `window-state.json` and the `Cal:` label, and says that a damaged file fails with
      no retry. grep finds no "not saved between runs".
* [x] `testing.md` has one row per test file. `counts.py` prints `OK` for every file,
      including `test_volts_cal.py` and `test_state.py` (output in the run log).
* [x] README: grep finds no `<repository URL>`, no `2.000 V at`, no `no outside`. grep finds
      `volts-cal.json`, `gains`, and a "Volts correction" heading. The accuracy and
      generator figures equal the stage 135, 140, 145 and 200 results (the run log lists
      each figure with its source row).
* [x] README documents `window-state.json` (where, what it keeps, how to reset), the
      damaged-file message and what to do, and the `Cal:` status label.
* [x] `todo.md` Verification has one line per check with its stage and date; grep finds no
      "Before:" in `todo.md`. The `systems.md` Device and GUI lines name the volts
      correction, the generator trim and the window state.
* [x] Both `find` commands print nothing (the instruments `find` prints 4 bench data files, see the run log). Each touched file has a new **Updated** header.
      `uv run pytest -q` gives the baseline count. `git diff --stat` in `hantek6254\`
      shows `README.md` only.

## New corrections

## Run log

* 2026-12-03, run 1 (no USB, no bench, no instrument run).
  * Gate: stages 140–200 COMPLETE. Baseline `uv run pytest -q`: 438 passed.
  * `counts.py` before: DIFF for `test_smoke` (3 rows, no count), `test_transport` (2 rows,
    no count), `test_timing` (registry 20, collected 17), `test_volts_cal` (37, no row);
    13 files OK. After the edit: 17 files OK, total 438.
  * Edited `systems/acquisition.md`, `analysis.md`, `device.md`, `gui.md`, `testing.md`,
    `systems.md`, `todo.md`, product `README.md`. Greps: acquisition `Frame.gains` 1,
    `set_generator` 2, "No gain correction" 0; analysis "upstream keys only" 0, `gains` 7;
    device `VoltsCal` 5, `default_volts_path` 2, `GeneratorTrim` 2, `CalibrationFileError` 3,
    `_atomic_write` 1, `frontend.py`, `record.py`, `autocal.py`, `test_volts_cal.py` 1 each;
    gui `scope_factory`, `zero_calibration`, `gain_calibration`, `state.py`,
    `window-state.json`, `Cal:` 2 each, "no retry" 1, "not saved between runs" 0; todo
    "Before:" 0.
  * README greps: `<repository URL>`, `2.000 V at`, `no outside`, `.llm`, `instruments`,
    `crosscheck`, `capturecheck` 0; `volts-cal.json` 3, `gains` 4, `### Volts correction` 1,
    `window-state.json` 1, "Delete the file" 2, `Cal:` 1. Clone URL from `git remote get-url
    GitHub`.
  * README figures and source rows (`measurements/stages-110-on.md`): no file 1.5–5.8 % low
    by range, one channel 1.4–1.8 % off (130 gain row); ±0.5 % at 10 mV–10 V/div with 1, 2,
    4 channels (135 run 4 row); 5 mV/div within 0.35 % (145 check row: +0.10 to +0.33 %);
    2 mV/div ±2 % (G-15); output 2.08 V (135 `guilive` row); shorted CH2 < 0.06 mV and the
    −5.5 mV bench ground offset (145 offset row, stage 145 run log); AC −0.15 code,
    +0.03 %, tilt 0.11 % (200 `capturecheck` row); first frame 10–16 % (same row);
    generator no trim 1.0695 × set + 11.3 mV (130), −3.7 to −8.4 % and +244 ppm (200
    `gencheck` row, 130 clock row); trim DC −1.0 to +2.0 mV, square −0.29 to −0.51 %,
    1 ppm (140 trim row); CH1 +0.57 to +0.76 %, −2.2 % at 100 mV, −2.6 to −15.9 mV (200
    `gencheck` row); roll-off −0.66 / −8.28 / −18.8 dB (130 roll-off row).
  * Open question: the stage 145 figures differ little between channels (5 mV/div +0.10 to
    +0.33 %), so the README gives the figures of this unit with "Other units can be
    different". The user was not asked.
  * Checks: `find .llm -name '*.md' -size +40k` prints nothing. `find .llm/instruments
    -size +40k` prints 4 files in `instruments/crosscheck/data/raw/` (`amp.json`,
    `dc-passM.json`, `dc.csv`, `dc.json`): bench data from stage 138, not documents or
    code, and not to be deleted. `uv run pytest -q`: 438 passed in 10.78 s; I-03 438
    passed; I-01 no match. `git diff --stat` in `hantek6254\`: `README.md` only.

## Mandatory actions for the next run

* Do steps 1–10. No USB, no bench, no instrument run.
* Take every number from a run log or a `measurements` shard of the stage named. Do not
  copy a number from this plan into a document without checking it there. If a stage was
  `DROPPED`, document the code as it is and write that the stage was dropped.
* The end-user README must not name `.llm` paths or instruments.
* At the close, delete `.llm/scratch/stage-210/`.

## Optional fixes

* None.

## Open questions

* Does the user want the README Accuracy figures for this one unit only, or as typical
  values? Ask at step 7 if the stage 145 figures differ much between channels.
