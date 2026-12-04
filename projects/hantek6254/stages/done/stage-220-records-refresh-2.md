# Stage 220 — Records refresh II

**Status:** COMPLETE
**Updated:** 2026-12-03
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `todo.md`, `corrections.md` (C-04).
* `specifications.md` (10 KB; all of it: this stage edits §11, §20, §30, §42, §43).
* `readme.md` of the project (2 KB; §40 Constraints).
* `invariants.md` (1 KB; I-02).
* `known-gaps.md` (4 KB).
* `.llm/handbook.md` §3 Size budgets only.
* `decisions.md` §70 Amplitude table as a ratio to the 4-input value only (lines 86–103 on
  2026-12-03). Do not read the rest of `decisions.md`.
* Boot read: about 32 KB at the 2026-12-03 sizes. Read `measurements/stages-110-on.md`
  rows only with `grep` at the step that needs a number.

## Objective

Stage 210 made the systems documents, `testing.md` and the product README correct. The
project reference files are still older. A model with no context reads them at boot and
trusts them. Make them match the code, the workspace, and the measurements of stages
100–210. No product change, no USB, no bench, no instrument run.

Stale items found in the backlog review of 2026-12-03 (line numbers of that date):

* `specifications.md` **Updated** 2026-11-28.
  * §11 line 25: "backlog 125 adds the window controls" (stage 125 is complete).
  * §20 lines 29–30: "Stage 106 result: 234 passed in 5.79 s" (stage 210: 438 passed). The
    run commands do not name `--install-shortcut`, `--remove-shortcut`, the per-unit files
    (`zero-trim.json`, `gain-match.json`, `volts-cal.json`, `window-state.json`) or the log.
    The dependency versions are of 2026-11-28; compare them with `hantek6254/uv.lock`.
  * §30 lines 58–64: the workspace tree names `Hantek-6000_Ver2.2.7_D20220325\`,
    `hantekdriver\` and `hanteksdk\`. On 2026-12-03 the root holds `.llm\`, `hantek6254\` and
    `hanteksdk.zip` only. Lines 66–73 list the product files of stages 010–090 only.
  * §42 lines 139–141: compensation output "0 to 2.0 V … ASSUMPTION … not a reference
    (G-03)". Stage 135 measured about 2.08 V with the volts correction; G-03 is closed.
  * §43: the optional `pnputil /remove-device` line. Keep it, and mark it as a user task
    that no stage does.
* Project `readme.md` §40 lines 39–42: the Hantek driver packages `oem213.inf`,
  `oem219.inf` "are in the Windows driver store" (the user removed them on 2026-11-28,
  `specifications.md` §43), and "tested on macOS only … not verified" (G-03 closed by
  stage 100; G-07 is the bandwidth that stays).
* `decisions.md` §70 "Why" cites "stage 100: 2.000 V at 1 V/div" as the correct gain. Stage
  130 found the scope 1.5–5.8 % low against the meter, and the compensation output is about
  2.08 V. The decision (the table as a ratio) stays: it is a ratio between modes.
* `invariants.md` I-02: the check command carries "ASSUMPTION: this value exists on this
  PC".
* `.llm/handbook.md` §3: the cap command is only `find .llm -name '*.md' -size +40k`. C-04
  adds `find .llm/instruments -size +40k`. Put the rule in the handbook, then retire C-04.
* `known-gaps.md`: no row says that the FNIRSI meter itself was never checked against an
  outside reference. Every volts figure since stage 135 is relative to that meter (stage
  130 Open questions; README "Accuracy").

## Not in this stage

* Any product file. The product repository gets no commit.
* `systems/*.md`, `testing.md`, the product README (stage 210 did them).
* The triage of the done-stage leftovers: the backlog review of 2026-12-03 did it (see
  `backlog.md` **Updated** line).
* `instruments/crosscheck/handoff.md` and the instrument files.
* New measurements. Every number comes from a run log or a `measurements` shard.

## Deliverables

* `specifications.md`: §11, §20, §30, §42, §43 as listed in Objective. §30: replace the
  stage-by-stage file prose with the current tree from `git ls-files` in `hantek6254\`
  (folders and one line per module group; no test-by-test list: `testing.md` §20 has it).
  New **Updated** line.
* Project `readme.md` §40: current constraints (WinUSB through Zadig, Memory Integrity on,
  one tested unit, G-07 open).
* `decisions.md` §70: one appended line "Note (stage 220, 2026-12-03): …" that names the
  wrong premise and says that the decision stays. Do not change the Decision or Why text.
* `invariants.md` I-02: the result of the check command (read only, no change to Windows).
  If it returns 1, remove the ASSUMPTION. If the value does not exist, keep the ASSUMPTION
  and record the output.
* `.llm/handbook.md` §3: the cap check is two commands (`*.md` in `.llm`, every file in
  `.llm/instruments`) and says that data files in `instruments/*/data/` are not source files.
  Keep the handbook under 12 KB.
* `corrections.md`: remove C-04 and add one sentence in the header comment that C-04 moved
  to `handbook.md` §3 in stage 220.
* `known-gaps.md`: new row G-24 "The FNIRSI meter is the volts reference since stage 135; it
  was not checked against an outside reference." Impact: every volts and generator figure
  is relative to the meter. Planned stage: none (needs a precision reference that the user
  has not got). New **Updated** line.
* Records: `todo.md`, `measurements` (verification row), the stage file, the root
  `readme.md` row.

## Initial plan

1. Boot. Make sure that stage 210 is `COMPLETE` in the `todo.md` table. Baseline
   `uv run pytest -q` in `hantek6254\` (count and time; no product change follows).
2. `ls` the workspace root and `git ls-files` in `hantek6254\`. Read `hantek6254/uv.lock`
   for the package versions (`grep -A1 '^name = "pyqt6"'` and the others in §20).
3. Edit `specifications.md` with a script written by the Write tool (C-01): read bytes, keep
   the line endings, one assert per replaced text. Check the result with `grep`.
4. Edit the project `readme.md` §40, `decisions.md` §70 (append only), `known-gaps.md` (G-24).
5. Run the I-02 command in PowerShell (read only). Edit `invariants.md`.
6. Edit `.llm/handbook.md` §3 and `corrections.md` (C-04 out).
7. Checks: `find .llm -name '*.md' -size +40k`, `find .llm/instruments -size +40k` (only
   files under `instruments/crosscheck/data/` may print), `wc -c .llm/handbook.md`
   (< 12 KB), the greps of the acceptance criteria, `uv run pytest -q`.
8. Records. Commit `.llm` only: `stage-220: close (records)`.

## Acceptance criteria

* [x] `specifications.md`: grep finds no `backlog 125`, no `234 passed`, no
      `Hantek-6000_Ver2.2.7`, no `hantekdriver\`, no `(G-03)`. §30 names `frontend.py`,
      `generator.py`, `state.py` and `launcher.py`. §20 names `volts-cal.json` and
      `window-state.json`. The §20 versions equal `uv.lock`.
* [x] Project `readme.md`: grep finds no `oem213` and no `macOS only`.
* [x] `decisions.md` §70 has the stage 220 note; `git diff` shows only added lines there.
* [x] `invariants.md` I-02 holds the command result of the run date.
* [x] `handbook.md` §3 has both find commands; `handbook.md` < 12 KB; `corrections.md` has
      no C-04 row.
* [x] `known-gaps.md` has G-24.
* [x] `uv run pytest -q` gives the baseline count. `git status` in `hantek6254\` is clean.

## New corrections

## Run log

### Run 2026-12-03 (claude-opus-5-5)

* **Did:** Gate: stage 210 COMPLETE. Baseline `uv run pytest -q`: 438 passed in 10.52 s.
  Workspace root: `.llm\`, `hantek6254\`, `hanteksdk.zip`. `uv.lock` versions equal the
  §20 list of 2026-11-28 (pyusb 1.3.1, libusb-package 1.0.30.1, numpy 2.5.5, PyQt6 6.12.1,
  pyqtgraph 0.14.0, pytest 9.2.0). Edited `specifications.md` (§10 two items, §11, §20
  baseline, shortcut commands, user files, versions; §30 new trees; §42 compensation output
  about 2.08 V, not a reference; §43 user task), project `readme.md` §40, `decisions.md` §70
  note (5 lines added, 0 removed), `invariants.md` I-02, `known-gaps.md` G-24, `handbook.md`
  §3 (two find commands, data files have no cap), `corrections.md` (C-04 row out, header
  note). Optional fix done: `glossary.md` volts factor, volts correction, generator trim,
  window state.
* **Deviations from the initial plan:** §30 does not name the three old vendor folders (the
  criterion greps for them); it says that they are gone. §10 Purpose also got the generator
  and the per-unit corrections.
* **Verification:** `specifications.md` greps: `backlog 125` 0, `234 passed` 0,
  `Hantek-6000_Ver2.2.7` 0, `hantekdriver\` 0, `(G-03)` 0; `frontend.py`, `generator.py`,
  `state.py`, `launcher.py`, `volts-cal.json`, `window-state.json` 1 each. Project
  `readme.md`: `oem213` and `macOS only` 0. I-02 command (PowerShell, read only): 1.
  `handbook.md` 8283 bytes; `corrections.md` `| C-04 |` 0. `find .llm -name '*.md' -size
  +40k`: nothing. `find .llm/instruments -size +40k`: the 4 data files in
  `instruments/crosscheck/data/raw/` (`amp.json`, `dc-passM.json`, `dc.csv`, `dc.json`), no
  source file. `uv run pytest -q`: 438 passed in 10.85 s. `git status` in `hantek6254\`:
  clean. I-03 and I-01 not run again: no product change.
* **Stopped because:** complete.

## Mandatory actions for the next run

* Do steps 1–8. No USB, no bench, no instrument run, no product change.
* Take every number from a run log or a `measurements` shard. Do not copy a number from
  this plan without checking it there.
* Append to `decisions.md`; never rewrite a decision.

## Optional fixes

* `glossary.md`: add "volts factor", "volts correction", "generator trim", "window state"
  if they are missing.

## Open questions

* None.
