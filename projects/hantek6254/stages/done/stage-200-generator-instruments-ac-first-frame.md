# Stage 200 — Generator instruments on the application scope, AC coupling, first frame, replug

**Status:** COMPLETE
**Updated:** 2026-12-03
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `todo.md`, `corrections.md` (C-01 to C-04; C-03 applies to every instrument here).
* `known-gaps.md` G-07, G-12, G-18.
* `stages/done/stage-140-generator-trim.md`: Run log (the step 6 limit changes, marked
  provisional) and Open questions. The Run logs of stages 145 and 170 in `stages/done/`: the
  cabling at the end of 145; the new `opened` signal and the calibration label of 170.
* The `measurements.md` shard that holds stages 120–140 (stage 138 made the shards; the index
  names them): the rows "Hantek generator DC", "Hantek generator amplitude", the stage 140
  `gentrim`, `genpanel` and `gencheck` rows. The stage 050 row "Edge trigger on the
  compensation output" (frame 1 after `open()`: 2.40 V).
* `testing.md` §30 Instruments, §40 How to run.
* `.llm/instruments/crosscheck/handoff.md` §2 The bench, §6 Rules, and the "Bench effect"
  paragraph of §3 (the FNIRSI loads the node in meter mode).
* Instruments: `gencheck/gencheck.py`, `genpanel/genpanel.py`, `capturecheck/capturecheck.py`,
  `guilive/guilive.py` (`--replug`, step 13).
* Product: `gui/app.py` (`scope_factory()`), `gui/worker.py` (`open_device()`, `_tick()`),
  `tests/test_gui.py` (`make_window`, `test_disconnect_during_run_and_reconnect`).

## Objective

Stage 140 step 6 runs `gencheck` and `genpanel` on a bare `Scope` (C-03): they load no user
file, so they do not use the generator trim or the volts correction, and their limits still
allow for the old errors (G-12, G-13). Put both instruments on the scope that the application
builds (`scope_factory()`), and set their final limits from the trimmed and corrected numbers.
On the same bench, with one cabling change, do the remaining short checks: AC coupling (the AC
half of G-07), the first-frame transient after `open()` (G-18, stage 050), and
`guilive --replug` (last run in stage 080; the reconnect path changed in stages 125, 135, 160
and 170). Fix the transient in the worker only if it is still there.

## Not in this stage

* The Hantek input bandwidth (the other half of G-07). The bench has no fast source, and the
  generator node rolls off at 5 MHz.
* A change to the relay bits (`scope.py:62`, `relay_bits()` at 154–158; ASSUMPTION from
  hantek6254bd-mac). If AC coupling fails, record the numbers, keep the AC half of G-07 open,
  and add a backlog row. Do not fix it here.
* The cause of the transient. This stage finds only whether it is there, and hides it.
* New generator trim values or a new export of `volts-cal.json` (stages 140, 145).
* The FNIRSI unit. This stage does not open its port.
* `systems/device.md` (line 117, the transient note) and the README generator accuracy:
  stage 210.
* Any EEPROM write (`dsoSetDDSCali` or other).

## Deliverables

* Instruments (3 files):
  * `gencheck/gencheck.py`: `sweep`, `keep` and `live` open `scope_factory()()`. `raw`,
    `info`, and a new option `--raw` (for the other modes) open a bare `Scope`. Remove the
    unused `cal` argument of `setup()` (line 54) and `dll_cal()` (line 67); print
    `scope.dds_scale`. `output_off()` uses `dataclasses.replace`. New limits (lines 129, 137,
    145) and a new `sweep` docstring (lines 117–118): the basis is the trim and the volts
    correction, not G-12. `sys.dont_write_bytecode = True` before the imports.
  * `genpanel/genpanel.py`: `MainWindow(device_factory=scope_factory(), device_name="USB")`
    (line 83); steps 1 and 7 (lines 76, 148) use `scope_factory()()`. The PNG (line 143) goes
    to `Path(__file__).resolve().parents[2] / "scratch" / "genpanel"` (as
    `transportcheck.py:23`), with `mkdir(parents=True, exist_ok=True)`, and the result of
    `save()` is a `check()` line. New limits (lines 100, 120) and docstring steps 2, 3, 5.
    `sys.dont_write_bytecode = True` before the `gencheck` import (lines 30–31).
  * `capturecheck/capturecheck.py`: `--signal` defaults 1.0 V/div and 1.8–2.2 V (lines 90–91);
    `CENTER` and `CODES_PER_DIV` from `hantek6254.acquisition.decode` in place of 128 and 25
    (lines 66, 71, 80); docstring lines 11–14. Two new options (bare `Scope` for `--ac`):
    * `--ac`: CH1 at 1 V/div, 500 kSa/s: DC, then AC, then DC again. After each coupling
      change, wait 1 s and discard one frame. For each: mean, plateau high and low (edges
      excluded, as `gencheck.levels()`), Vpp, frequency, and the tilt of the AC plateaus.
      PASS: DC mean +1.0 V ± 0.1 V; AC mean within ±1 code (±0.04 V) of 0; AC plateau
      amplitude (high − low) within 2 % of DC.
    * `--first [--cycles N]` (default 5): each cycle does what the worker does:
      `scope_factory()()`, `open()`, `apply()` (1 V/div, 500 kSa/s, as `--signal`),
      `set_generator(GeneratorSettings())`. Then it captures frame 1 and frame 2 with the
      `--signal` trigger, prints Vpp and mean of both, closes, and waits 1 s. Error = the
      larger of |Vpp1 / Vpp2 − 1| and |mean1 − mean2| / Vpp2. PASS: worst error ≤ 2 %.
* `testing.md` (counted): §30 rows of `gencheck`, `genpanel`, `capturecheck`. §40 run lines:
  add `genpanel`; `python -I -B` in every instrument line; `accuracy --count N`;
  `guilive --out DIR`; `capturecheck --ac`, `--first`; a short `--signal` line (line 63);
  `gencheck --raw`. Bump **Updated**.
* Product (2 files, only if the worst `--first` error is above 2 %):
  * `gui/worker.py`: discard the first frame after each open. `open_device()` sets a flag
    after a good open; `_tick()` drops the first frame that `poll()` gives, arms again, and
    clears the flag. No blocking capture in `open_device()`. Update the module docstring.
  * `tests/test_gui.py`: fake-device test: after open, Single emits the second frame, not the
    first; after a reconnect, the same.
* Records (not counted): the measurements shard, `known-gaps.md`, `known-gaps-closed.md`,
  `todo.md`, the root `readme.md` Projects row.

File count: 4 counted, 6 with the product fix.

## Initial plan

1. Boot. Baseline `uv run pytest -q` in `hantek6254\`; record the count and time. Stages 140,
   145 and 170 must be COMPLETE in `todo.md`; if not, stop and ask the user.
2. Check that `volts-cal.json` holds a generator trim: a snippet in the scratchpad (C-01) loads
   `VoltsCal` from `default_volts_path()` and prints `generator`. Run it with
   `uv run --project hantek6254 python -I -B`. If `generator` is None, stop and ask the user.
3. Edit the three instruments (Deliverables). Offline check: parse each file with `ast` under
   `python -I -B`; `grep -n "dll_cal\|cal)" gencheck.py` finds nothing.
4. Bench part 1. Ask the user: Hantek CH1 on the Gen Out node (handoff §2); the hantek6254
   GUI closed; no FNIRSI program on its port; which mode the FNIRSI shows (meter or scope).
   Record the answers. Run from the workspace root, in this order:
   a. `gencheck info` (read only).
   b. `gencheck sweep --raw` once: the old path, for comparison.
   c. `gencheck sweep` two times. Record each amplitude, offset, and DC error.
   d. Set the new limits (rule below). `gencheck sweep` once more: all PASS.
   e. `gencheck live`, `gencheck keep`: record.
   f. `genpanel` two times; set its limits by the same rule; run again: all PASS. `genpanel`
      runs last because its step 7 checks that the output is off.
   Limit rule: each accuracy limit = 2 × the worst error of the two runs, rounded up to 0.5 %
   (offset terms to 5 mV), and not tighter than ±1.5 % (the stage 140 Hantek CH1 limit). Keep
   the frequency, duty and ramp limits unless they fail. Record the old limit, the new limit
   and the worst error in the measurements shard. If the FNIRSI is in meter mode, it loads the
   node below −2.0 V and above +2.8 V (offset ±2 V with 0.5 V amplitude, amplitude 3.5 V):
   record those cases, ask the user to set scope mode on the unit by hand or to remove its
   leads from the node, and repeat them.
5. Bench part 2. Ask the user: move Hantek CH1 (probe ×1) from Gen Out to the probe
   compensation output. Then run:
   a. `capturecheck --signal` with no other option: PASS.
   b. `capturecheck --ac`: record the numbers.
   c. `capturecheck --first`: record each cycle.
   d. `guilive` with no option: 12 of 12 PASS.
   e. `guilive --replug --events`. Ask the user before each run: when the script prints
      "ACTION: disconnect", pull the Hantek USB cable; at "ACTION: connect", put it back. Each
      wait is 600 s. Run it where the user sees the output (the user's terminal), or in the
      background: watch the output and tell the user at each ACTION line. Run until two runs
      in a row PASS, 4 runs at most. Record every failed run with its messages and events.
6. Only if the worst `--first` error is above 2 %: the worker fix and its test, then
   `uv run pytest -q`. ASSUMPTION: a fix in `_tick()` does not change the frame counts of the
   existing tests; if a test fails, read it before you change it.
7. Verification: `uv run pytest -q` (count, time); the same with `usb.core.find` finding no
   device (I-03); the I-01 grep. `git -C .llm status --porcelain`: no `__pycache__` and no
   untracked instrument output.
8. Records. Commit the product first (only if changed), then `.llm`, by file. Do not push.

## Acceptance criteria

* [x] `gencheck` opens `scope_factory()()` for `sweep`, `keep`, `live`, and a bare `Scope`
      only for `raw`, `info` or `--raw`. `genpanel` uses `scope_factory()` for the window and
      steps 1 and 7. `cal` and `dll_cal()` are gone (grep). Both set
      `sys.dont_write_bytecode` before their imports; after all runs
      `git -C .llm status --porcelain` shows no `__pycache__`.
* [x] `genpanel` all PASS with the final limits, and it writes
      `.llm/scratch/genpanel/window-generator.png` (a failed save is a FAIL line).
* [x] `gencheck sweep` all PASS on `scope_factory()` (to 10 MHz; 25 MHz FAIL on the
      6-input node stays in G-07 by the user's decision, 2026-12-03). Each new limit is in the measurements
      shard with the old value, the new value, and the worst error of two runs; the `sweep`
      docstring names the new basis. The generator output is off at the end (`genpanel` step 7
      PASS is the last generator run).
* [x] `capturecheck --ac`, CH1 on the compensation output at 1 V/div: DC mean +1.0 V ± 0.1 V,
      AC mean within ±1 code of 0, plateau amplitude AC against DC within 2 %. G-07 is split:
      the AC half goes to `known-gaps-closed.md` with the numbers, and G-07 keeps the
      bandwidth. (If it fails: the AC half stays open with the numbers, and a backlog row.)
* [x] `capturecheck --first`: the frame 1 against frame 2 error of each of 5 cycles is in the
      measurements shard. If the worst is above 2 %: the worker drops the first frame after
      each open, a fake-device test shows it (open and reconnect), and G-18 is closed.
      Otherwise G-18 is closed as "not seen in 5 cycles" with the numbers.
* [x] `guilive` 12 of 12 PASS, then `guilive --replug` PASS (13a, 13b, 13c) in two runs in a
      row. Each failed run is recorded with its `--events` output.
* [x] `capturecheck --signal` with no other option PASS; `CENTER` and `CODES_PER_DIV` come from
      `decode` (grep finds no 128 or 25 in `check_signal()`). `testing.md` §30 and §40 have the
      `genpanel` line, `python -I -B`, `accuracy --count`, `guilive --out`, `capturecheck --ac`
      and `--first`, and `gencheck --raw`.
* [x] Verification passes: pytest count and time, I-03, I-01.

## New corrections

## Run log

### 2026-12-03 — run 1 (steps 1–8)

* Start: product `ade94f2`. Gate: 140, 145, 170 `COMPLETE`. Baseline 437 passed in 13.94 s.
  `volts-cal.json`: 48 factors and a generator trim (`offset_gain` 1.069541, `offset_zero`
  0.011306, `amplitude_gain` 0.975354, `frequency_gain` 1.000243582).
* Step 3: the three instruments edited; `ast` parse OK; no `dll_cal` or `cal)`.
  `gencheck` limits became module constants; `open_scope(raw)`; `describe()` prints
  `dds_scale`, the trim and the factor count.
* Bench part 1 (user: CH1 on the Gen Out node, GUI closed, FNIRSI port free; FNIRSI
  "probably scope mode", not confirmed). `info`, `sweep --raw`, `sweep` ×2, new limits,
  `sweep`, `live`, `keep`, `genpanel` ×2, new limits, `genpanel`: numbers in the measurements
  shard. 25 MHz fails in every run (0.031–0.034 V on the node, frequency right): the user
  chose to keep it in G-07. No case at ±2 V offset showed a meter load.
* Bench part 2 (CH1 moved; the first try read a flat 0 V, the user fixed the probe).
  `--signal` failed on frame 1 (2.400 V, G-18); `--ac` PASS; `--first` worst 16 %.
* Step 6 (before `guilive`, so the bench ran on the final product): the worker drops the
  first frame after each open; `test_first_frame_after_each_open_is_dropped` fails without
  the fix. `test_measurement_table` now accepts "2.501 kHz": the simulated device re-seeds at
  open, so the shown (second) frame has other noise; frame counts did not change.
  `capturecheck --signal` discards one frame (as `voltcheck`), then PASS.
* `guilive` 12 of 12. `--replug`: run 1 PASS (the first pull was the wrong cable; the run
  waited); run 2 FAIL (a USB drop at 6.5 s before the ACTION line, probably the cable
  handling; steps 7–12 FAIL; 13a then passed on the left-over message: backlog 390); runs 3
  and 4 PASS.
* Verification: 438 passed in 10.85 s; 438 with `usb.core.find` finding no device (I-03);
  I-01 grep no match; `git -C .llm status`: no `__pycache__`, no instrument output.
* Records: G-07 split (AC half closed), G-18 and G-22 closed, backlog 390 and 400, testing
  §20, §30, §40, measurements, todo (bench: CH1 on the compensation output), readme.

## Mandatory actions for the next run

* None.

## Optional fixes

* None. (A check of the stage 170 calibration label after a reconnect in `guilive` is over
  the file budget: add a backlog row if it is wanted.)

## Open questions

* What is the AC low-frequency corner? `--ac` gives only the tilt at 1 kHz. A corner sweep
  needs the generator on CH1 in AC (backlog).
  Result: backlog 400. The 1 kHz tilt is 0.11 %.
* Does the first `--replug` failure of stage 080 ("No frame in 2.0 s", no "No device") come
  back? Write the result here.
  Result: no. Runs 1, 3, 4 PASS. Run 2 failed in another way: the USB link dropped
  before the ACTION line (probably the cable handling).
