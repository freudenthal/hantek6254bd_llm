# Stage 138 — Bench data out of scratch

**Status:** COMPLETE
**Updated:** 2026-11-29
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `todo.md`, `corrections.md` (C-01, C-04).
* `stages/done/stage-135-volts-correction.md` **Open questions** (the move that it defers).
* `handbook.md` §4 The split rule, §7 Instruments and scratch; `templates/index.md`.
* `.llm/instruments/crosscheck/handoff.md` §3–§5.
* `.llm/instruments/crosscheck/bench.py`: the constants (lines 20–23), `write_csv()`,
  `write_rows()`, `read_rows()`, `open_hantek()`, `session()`, `enter_meter()`, `load_fits()`.
* `.llm/instruments/crosscheck/gain.py`: the module docstring, `cmd_gaincheck()`,
  `cmd_export()`.
* `.llm/instruments/crosscheck/crosscheck.py`: `cmd_info()` (the `BEFORE` write, lines
  56–65) and `cmd_dcfit()`.
* `.llm/instruments/readme.md`, `.llm/.gitignore`.

## Objective

The only copies of the `volts-cal.json` inputs and of the FNIRSI restore state are in
`.llm/scratch/crosscheck/`. That folder is git-ignored (`.llm/.gitignore`: `scratch/**`). The
exit checklist (`.llm/readme.md`) deletes the scratch of a complete stage. One normal cleanup
loses hours of bench data. Put the inputs and the raw passes under git in
`.llm/instruments/crosscheck/data/`. Make the instrument read them from there. Keep scratch as
the output folder. Then delete the scratch of done stages. This stage has no bench work and no
USB call. It runs before stage 140.

## Not in this stage

* Any bench run, and any `crosscheck` subcommand that opens USB. Only `export` and `dcfit`
  run (no USB).
* `crosscheck.py` edits: `sys.dont_write_bytecode`, explicit imports, the volts and trim
  status in `info` (backlog 330).
* The `handbook.md` §3 cap command for `*.py` and the retirement of C-04 (backlog 220).
* A change to the `export` factors or its reference text. Stage 145 changes the text.
* A new `decisions.md` section. Stage 140 takes the next free number (§170).
* The product repository.

## Deliverables

* Moves (copy, then `git add` by file; not counted as edits). The list comes from a grep of
  the reads in `bench.py`, `gain.py`, `crosscheck.py` (step 2). Expected:
  * `data/`: `dc-fit.csv` (`load_fits()`), `gaincheck-run1.csv`–`gaincheck-run3.csv` (the
    `export` glob), `fnirsi-before.json` (`BEFORE`), `amp.csv` and `clock.csv` (stage 140
    `export` reads them).
  * `data/raw/`: `dc.json` (`read_rows()` in `dcfit` and `dc --resume`), `dc.csv`,
    `dc-passM.json`, `amp.json`, `load.csv`, `match.csv`, `rolloff.csv`, and
    `gaincheck-points-run1.csv`–`run3.csv` (the points of the three kept fits). About
    635 KB, so that the fits can be made again without bench time.
* Files counted (6): `bench.py`, `gain.py`, `handoff.md`, `instruments/readme.md`,
  `.llm/.gitignore`, `measurements.md` with its shards.
* Instrument `.llm/instruments/crosscheck/`:
  * `bench.py`: `DATA = Path(__file__).resolve().parent / "data"`. `BEFORE = DATA /
    "fnirsi-before.json"`. `load_fits()` reads `DATA / "dc-fit.csv"`. `read_rows(name)` reads
    `OUT / name.json`; if it is absent, `DATA / "raw" / name.json`. `OUT` stays
    `.llm/scratch/crosscheck` (all writes). `open_hantek()` docstring: "zero trim and gain
    match only; no volts correction or generator trim (raw codes)". The `session()` message
    names `data/fnirsi-before.json`.
  * `gain.py`: `cmd_export()` globs `DATA / "gaincheck-run*.csv"`. `gaincheck` writes
    `gaincheck.csv` and `gaincheck-points.csv` to `OUT`, as now. New `keep_run(data=DATA)`
    and option `gaincheck --keep`: after a complete run, copy `OUT/gaincheck.csv` to
    `data/gaincheck-run<N>.csv` and the points to `data/raw/gaincheck-points-run<N>.csv`,
    N = 1 + the highest number in `data/`. Print both names. Without `--keep`, nothing goes
    to `data/`. The module docstring names `data/gaincheck-run*.csv` and `--keep`, not
    `gaincheck.csv`, as the `export` input.
  * `handoff.md`: §3 says where the inputs (`data/`) and raw passes (`data/raw/`) are, and
    names the `measurements` shard. §4: run line with `python -I -B`; the `export`,
    `gaincheck`, `info`, and `dc` rows: inputs from `data/`, output to scratch, a run becomes
    an input only by `gaincheck --keep` or by a copy that a stage plan names; no rename by
    hand; the `BEFORE` path. §5: the `open_hantek()` text as above; `data/` holds frozen
    inputs only.
* `.llm/instruments/readme.md`: one line: frozen input data that a document cites may live in
  `<instrument>/data/`; an instrument adds a file there only by an explicit step.
* `.llm/.gitignore`: add `__pycache__/`. Delete the untracked
  `.llm/instruments/crosscheck/__pycache__/`.
* `measurements.md` (counted as one file with its shards): shard it by stage range (handbook
  §4 step 5) into `measurements/stages-030-107.md` (about 22 KB) and
  `measurements/stages-110-on.md` (about 8 KB). The parent becomes an index from
  `templates/index.md` (≤ 6 KB): one line per shard, and "append new rows to the last shard".
* Records (not counted): `stages/stage-140-generator-trim.md` **Required reading** only (the
  line "`measurements.md`, the stage 130 rows" names `measurements/stages-110-on.md`; stage
  140 is NOT STARTED); `testing.md` §30 `crosscheck` row and §40 run line (`-B`, `--keep`);
  `todo.md`.

## Initial plan

1. Boot. Baseline `uv run pytest -q` in `hantek6254\`. Save `git -C .llm status --porcelain`.
2. Grep the reads: `grep -nE "OUT|BEFORE|read_rows|load_fits|glob" bench.py gain.py
   crosscheck.py` in `.llm/instruments/crosscheck/`. Compare with the list in
   **Deliverables**. If a read is not in the list, add the file and record it in the run log.
3. `mkdir -p data/raw`. Copy each file from `.llm/scratch/crosscheck/` (copy, do not move).
   `cmp` each copy with its source.
4. The `bench.py` and `gain.py` changes. Write any helper script to the scratchpad with the
   Write tool (C-01).
5. Offline `export`. Use `hantek6254\.venv\Scripts\python.exe -I -B` directly, not `uv run`:
   ASSUMPTION: `uv run` with another `LOCALAPPDATA` uses another uv cache and can try a
   download. Make a temporary folder T and copy the user `gain-match.json` to
   `T\hantek6254\`. Run `crosscheck.py export` with `LOCALAPPDATA=T` for that process only.
   Load the new file and `%LOCALAPPDATA%\hantek6254\volts-cal.json` with `VoltsCal.load()`
   and the device string of the gain match file. Compare `device`, `factors`, `reference`.
6. `keep_run()`: a scratchpad script calls it on a temporary copy of `data/`. It must give
   `gaincheck-run4.csv` and `raw/gaincheck-points-run4.csv`.
7. `handoff.md`, `instruments/readme.md`, `.gitignore`, `testing.md`. Delete
   `instruments/crosscheck/__pycache__/`.
8. Shard `measurements.md` with a script (do not read the whole file into context). Keep the
   row order. Check that the shards hold the same rows as the old table. Write the index.
   Change the stage 140 **Required reading** line.
9. Commit `.llm` by file: `stage-138: export inputs and raw passes to crosscheck/data`.
10. Ask the user before the delete. Name what goes: all of `.llm/scratch/crosscheck/`,
    `scratch/guilive/`, `scratch/guishot/`, `scratch/transportcheck/`, the empty
    `scratch/stage-030/`. Keep `scratch/readme.md`. Delete only after the commit of step 9
    and a clear yes.
11. Offline `dcfit` (no `dc.json` in scratch now): it reads `data/raw/dc.json`. `cmp` the new
    `scratch/crosscheck/dc-fit.csv` with `data/dc-fit.csv`. Run step 5 again. Then
    `git -C .llm status --porcelain` must be empty.
12. Records. Commit `.llm`: `stage-138: close`. Do not push.

## Acceptance criteria

* [x] `git -C .llm ls-files instruments/crosscheck/data` lists the inputs and the raw files
      of **Deliverables** (and any file that step 2 added). Each copy was `cmp`-equal to its
      scratch source before the delete.
* [x] `grep -nE 'OUT ?/ ?"(dc-fit|fnirsi-before)|OUT\.glob' bench.py gain.py crosscheck.py`
      gives no match. `OUT` is still `.llm/scratch/crosscheck`; `BEFORE` is under `DATA`.
* [x] Offline `export` (step 5): `VoltsCal.load()` of the new and the current file gives the
      same `device` and the same `factors` (46); `reference` differs only in its date.
* [x] `dcfit` with no scratch `dc.json` reads `data/raw/dc.json`; its `dc-fit.csv` is
      `cmp`-equal to `data/dc-fit.csv`.
* [x] `keep_run()` on a copy of `data/` gives `gaincheck-run4.csv` and
      `raw/gaincheck-points-run4.csv`. `grep -n "rename" handoff.md` gives no match, and
      `grep -n "scratch" handoff.md` shows only the output folder. `grep -n "no volts
      correction" bench.py handoff.md` matches `open_hantek()` and §5.
* [x] `.llm/.gitignore` has `__pycache__/`. `instruments/readme.md` allows
      `<instrument>/data/`. `ls .llm/scratch` shows `readme.md` and this stage's output
      only. After step 11, `git -C .llm status --porcelain` is empty.
* [x] `measurements.md` index ≤ 6 KB (`wc -c`). Each shard ≤ 40 KB. The shards together hold
      the same table rows as the old file (sorted rows compared). Stage 140 **Required
      reading** and `handoff.md` §3 name `measurements/stages-110-on.md`.
* [x] `uv run pytest -q` gives the baseline count (no product change), with count and time.

## New corrections

## Run log

### Run 2026-11-29 (claude-opus-5-5)

* **Did:** Steps 1–9. Baseline 322 passed in 7.82 s. The grep of step 2 found no read
  outside the list. 17 files copied to `data/` (7) and `data/raw/` (10), 675 166 bytes, each
  `cmp`-equal to its scratch source. `bench.py`: `DATA`, `BEFORE` under `DATA`,
  `load_fits()` from `DATA`, `read_rows()` falls back to `data/raw/` and prints the path it
  read. `gain.py`: `keep_run()`, `gaincheck --keep`, `export` globs `DATA`. Offline `export`
  (temporary `LOCALAPPDATA`): same device, same 46 factors, same reference text (same date);
  the real `%LOCALAPPDATA%\hantek6254\*.json` hashes did not change. `keep_run()` on a copy
  of `data/` gave `gaincheck-run4.csv` and `raw/gaincheck-points-run4.csv`.
  `measurements.md`: index 613 bytes; `stages-030-107.md` 21 950 bytes (89 rows),
  `stages-110-on.md` 8 517 bytes (28 rows); the sorted rows are the same as the 117 old rows.
* **Deviations from the initial plan:**
  1. Step 8 "keep the row order": the old table had one stage 107 row after the stage
     110–120 rows (a late append). The split by stage range puts it last in
     `stages-030-107.md`. The order in each shard is the old order.
  2. `load_fits()` now reads only `data/dc-fit.csv`. A new `dc` run writes its fit to
     scratch; `amp`, `match`, `rolloff`, `load`, `export` use it only after a stage plan
     copies it to `data/` (`handoff.md` §4 says so).
* **Steps 10–12:** the user said yes to the delete. Deleted `scratch/crosscheck/` (32
  files; not kept: gaincheck run 4 verification CSVs, `gaincheck-run*.txt`, `dc-quick*`,
  logs, `crosscheck-before-split.py`), `scratch/guilive/`, `scratch/guishot/`,
  `scratch/transportcheck/` (`calibration.bin`), the empty `scratch/stage-030/`. Offline
  `dcfit` read `data/raw/dc.json`; its `dc-fit.csv` was `cmp`-equal to `data/dc-fit.csv`.
  `export` again: PASS. `git -C .llm status --porcelain` empty. Final `uv run pytest -q`:
  322 passed in 8.70 s. No `.md` or `.py` file in `.llm` over 40 KB. The step 11 output was
  deleted at the close.
* **Left:** none.

## Mandatory actions for the next run

* None. The stage is COMPLETE. Stage 140 reads the `export` inputs from
  `.llm/instruments/crosscheck/data/`. Do not delete a file in `data/`.

## Optional fixes

* None.

## Open questions

* None.
