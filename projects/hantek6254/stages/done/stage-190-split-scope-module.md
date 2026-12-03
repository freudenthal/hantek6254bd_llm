# Stage 190 — Split scope.py by concern (no behaviour change)

**Status:** COMPLETE
**Updated:** 2026-12-03
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `todo.md`, `corrections.md` (C-01, C-02).
* `invariants.md` I-01, I-03, I-06.
* `known-gaps.md` G-07, G-15, G-16.
* Product: `device/scope.py` (all), `device/timing.py` (all), `device/__init__.py`,
  the import block of `device/calibration.py`, `tests/fake_usb.py`, `tests/test_scope.py`
  (`make_scope()`, `writes()`, and the model code that sets `scope.capture`, about lines
  490–520 and 650–700).
* Boot read (`.llm` files only): about 28 KB at the 2026-11-29 sizes. Read
  `systems/device.md` (11 KB) only at step 8, for its §Files list.

## Objective

`device/scope.py` has 921 lines and 45,991 bytes (2026-11-29). It mixes the capture state
machine with the zero and gain calibration procedures (lines 511–840, about 36 %). Cut it
into three new modules. Remove the dead and repeated code. Make the I-06 `ASSUMPTION:`
comments state what is really verified. The behaviour does not change: the tests do not
change and pass, and the USB write log of a fixed script is byte-identical.

The line numbers in this file are from 2026-11-29, before stages 140, 150 and 160 edited
`scope.py`. Find each item by its name, not by its line number.

## Not in this stage

* A behaviour change of any kind. A bug that you find goes to **Open questions**, not into
  the code. (G-16, the missing `FULL_SCALE_STEP` import, is stage 150.)
* `usb/transport.py`: the `WAKE_WRITES` `ASSUMPTION:` (lines 52–53) and the name
  `unknown_info` (backlog 320).
* The AC coupling comment after the stage 200 result (backlog 320).
* `calibration.py`: no edit. Stage 150 owns its load and save code.
* Test files: no edit. A shared test helper module is backlog 230.
* The rest of `systems/device.md` (stage 210). This stage changes only its §Files list.

## Deliverables

* Product (6 files counted):
  * `device/record.py` (new): `CMD_STATUS`, `CMD_ADDRESSES`, `STATUS_TRIGGERED`,
    `STATUS_READY`, `FULL_MEMORY_OVERRUN`, `TRIGGER_DELAY_TICKS`, `start_address()`,
    `trigger_index()`. Pure functions. Keep the hantek6254bd-mac adaptation line in the
    module text.
  * `device/frontend.py` (new): `ADC_DELAY`, `RELAY_DELAY`, `RELAY_SETTLE`, `RELAY_ON`,
    `RELAY_DC`, `RELAY_KEEP_MASK`, `DEFAULT_OFFSETS`, `OFFSET_COMMAND`, `relay_bits()`,
    `adc_mux()`, `gain_register()`. Pure functions. Keep the adaptation line.
  * `device/autocal.py` (new): `ZERO_*`, `GAIN_*` and `INPUT_RATES` constants; functions
    `calibrate_zero(scope, progress, channels)`, `calibrate_gain(scope, progress)`,
    `phase_amplitudes(scope, ...)`, and the private steps (`_zero_point`, `_scan_signals`,
    `_match_inputs`, `_input_errors`, `_match_fullscale`, `_refine_fullscale`,
    `_match_branches`, `_clamp_fine`, a new `_clamp_fullscale`).
  * `device/scope.py`: `SettingsError`, `CaptureError`, `Settings`, `Trigger`, `Frame`,
    the life cycle, `set_generator()`, the low-level helpers, `initialize_frontend()`,
    `validate()`, `apply()`, `_sync_adc_gain()`, `stream_gains()`, `dac_offset()`,
    `_send_offsets()`, and `arm()`, `poll()`, `read_frozen()`, `capture()`. Thin delegates
    with the same signatures: `Scope.calibrate_zero`, `Scope.calibrate_gain`,
    `Scope._phase_amplitudes` (`accuracy.py` lines 181, 225, 257, 261 and `gui/app.py`
    lines 42, 62 call them). `start_address` and `trigger_index` stay importable from
    `device.scope` (`tests/test_scope.py` line 13).
  * `device/timing.py`: comments only (the I-06 text below).
  * `device/__init__.py`: the module text names the new modules. No new export.
* Cleanup in the same edit (all found 2026-11-29):
  * Delete `_find_signals()` (717–719, no caller in src, tests or instruments) and the
    unused `AMPLITUDE_RANGE` import (22).
  * `_match_branches` uses `_clamp_fine` (776–777). One `_clamp_fullscale` helper replaces
    the two `FULL_SCALE_LIMIT` clamps (730, 743).
  * Keep the level in `found` as `(volts, low, high, level)`, so that
    `round((low + high) / 2)` is computed once per key (610, 615, 621, 624, 763, 770, 783).
  * `open()` loads the three user files through one helper (277–293). If stage 150 or 160
    made one, keep it.
  * `open()` reads `transport.id_string`, `unknown_info` and `fpga_version` directly, with no
    `getattr` default (270, 274, 276). `Transport` sets the first two in `__init__`
    (transport.py 128–130); `fpga_version` is a property (285). The only other transport,
    `Scope(transport=object())` in `test_simulated.py` line 45, never calls `open()`.
  * `import numpy as np` at the top of `autocal.py`, not inside the function (799).
  * `Frame.settings` has the type `Settings | None` (149).
* I-06 comment text:
  * `timing.py` `GAINS` (20–22): verified with the volts correction at 10 mV–10 V/div
    (stage 100 gain at 0.5–10 V/div; stage 135 within ±0.5 % of the FNIRSI meter at
    0.01–10 V/div). Keep `ASSUMPTION:` only for indices 0–1 (2 and 5 mV/div, codes 13 and
    10, G-15). If the stage 145 run log closed G-15 for these ranges, cite stage 145 and
    remove the label.
  * `timing.py` window (24–26): `after` is verified by the stage 100 address reply
    (end − trigger = post-trigger bytes + 8 to 56). Keep `ASSUMPTION:` only for
    `WINDOW_PRE_TICKS` and the margin in `before`.
  * `frontend.py` relays (scope.py 62–66): the bit list, plus bit 7 = bandwidth limit, never
    set (`references/hantek6254bd-mac.md` §42). The DC path is verified at 0.01–10 V/div
    (stage 135). Keep `ASSUMPTION:` only for AC coupling (G-07). Explain
    `RELAY_KEEP_MASK = 0x86`: the second write keeps bits 1, 2 and 7, clears the range bits
    3–6, and latches the relays (hantek6254bd-mac and libhantek6xx4 do the same).
* Records (not counted, as in stage 140): `systems/device.md` §Files (the three new modules
  and what moved), `measurements` (the verification row, in the current shard; stage 138
  shards the file), `todo.md`.

## Initial plan

1. Boot. Baseline `uv run pytest -q` in `hantek6254\` (count and time). Write the output of
   `git rev-parse HEAD` in the run log as the stage start. Make sure that stages 140, 150
   and 160 are `COMPLETE` in the `todo.md` table. If not, stop and ask the user.
2. Make `.llm/scratch/stage-190/`. Use this folder, not the session scratchpad: the
   baseline files must stay for a second run. Write three scripts there with the Write
   tool (C-01). Run each with `uv run python -I <script>` in `hantek6254\`, before any
   edit, and save the output as `<name>-before.txt`:
   * `writelog.py` (C-02): put `tests\` on `sys.path`, take `make_scope()` from
     `test_scope`. Script: `open()`; apply A = `Settings()`; apply B =
     `Settings((0.01, 0.5, 2.0, 10.0), ("DC", "AC", "DC", "DC"), 500e6, 16384, (0, 1))`;
     `arm(Trigger(source=1, falling=True, level=140, auto=True))`; put a 512-byte status
     reply (`b"\x02"` + 511 zero bytes: ready, not triggered) and a 512-byte address reply
     in `dev.bulk_replies` (full length: stage 150 refuses a short reply); `poll()`.
     Print each `dev.log` entry with `repr()`, then `clock.sleeps`.
   * `names.py`: an undefined-name scan with the standard `symtable` module (no network, no
     pyflakes). For each `.py` file in `src/hantek6254/device`: the module-level names that
     are assigned or imported, plus `dir(builtins)` and `__file__`, are bound. In every child table, print
     each symbol that `is_referenced()` and `is_global()` and is not bound, as
     `file: scope: name`. Print the count. Tested on 2026-11-29: it found exactly
     `scope.py: _match_fullscale: FULL_SCALE_STEP` (G-16). After stage 150 the count must be
     0. If it is not 0, stop and ask the user.
   * `api.py`: print `inspect.signature()` of `Scope.calibrate_zero`,
     `Scope.calibrate_gain` and `Scope._phase_amplitudes`. Then parse each
     `.llm/instruments/*/*.py` with `ast` (do not run the instrument). For each
     `from hantek6254... import` node, import the module and print `module.name` and `OK`
     or `MISSING`.
3. Make `record.py` and `frontend.py`. Move the code with no change. `scope.py` imports
   from them. `uv run pytest -q`.
4. Make `autocal.py`. Move the calibration code. Change `self` to `scope`. Rules:
   * Call `scope.capture()` and `scope.apply()` through the object at each call. The
     model tests replace `scope.capture` on the object (test_scope.py lines 514 and 697 on
     2026-11-29).
   * `_dacs`, `_fine`, `_fullscale`, `_gains` stay on the `Scope` object. The tests read
     them.
   * Import order: `autocal.py` imports `CaptureError`, `Settings`, `Trigger` from
     `.scope` at the top. `scope.py` imports `autocal` inside each delegate, so there is no
     import loop.
   `uv run pytest -q`.
5. The cleanup list. `uv run pytest -q` after it.
6. The I-06 comments.
7. Run the three scripts again (`<name>-after.txt`). Compare each pair with `cmp`.
   `uv run pytest -q`; the same with `usb.core.find` finding no device (I-03, as in stage
   135); the I-01 grep. `find src -name '*.py' -size +40k` and `wc -l` of the four
   `device/` modules.
8. Records (read `systems/device.md` §Files now). Commit the product, then `.llm`. Do not
   push.

## Acceptance criteria

* [x] `git diff <stage start> -- tests` is empty. `uv run pytest -q` passes with the same
      count as the baseline. I-03 and I-01 pass. Count and time in the run log.
* [x] `writelog-after.txt` is byte-identical to `writelog-before.txt` (`cmp` prints
      nothing). Thus C-02 needs no bench check.
* [x] `api-after.txt` is byte-identical to `api-before.txt`: the three signatures are the
      same, and every `from hantek6254` name of `.llm/instruments` resolves. This includes
      `Scope`, `Settings`, `Trigger` from `hantek6254.device.scope` (`crosscheck/bench.py`,
      `crosscheck/gain.py`, `gencheck/gencheck.py`).
* [x] `scope.py` has at least 380 fewer lines than at the stage start (about 330
      calibration lines plus about 80 lines of constants and helpers). `find src -name
      '*.py' -size +40k` prints nothing.
* [x] `names-after.txt` reports 0 undefined names in `src/hantek6254/device`.
* [x] grep finds no `_find_signals` in `src/` and no `AMPLITUDE_RANGE` in `scope.py` or
      `autocal.py`. `numpy` is imported at the top of `autocal.py`. `Frame.settings` is
      `Settings | None`. `open()` has one file-load helper and no `getattr(self.transport`.
      `_match_branches` calls `_clamp_fine`.
* [x] `timing.py` and `frontend.py` comments: `ASSUMPTION:` only on `GAINS` indices 0–1
      (or none, if stage 145 closed G-15), on `WINDOW_PRE_TICKS` and the `before` margin,
      and on AC coupling. `RELAY_KEEP_MASK` has its explanation. I-06 review in the run log.
* [x] Records updated: `systems/device.md` §Files names `frontend.py`, `record.py`,
      `autocal.py`; the current `measurements` shard has the verification row.

## New corrections

## Run log

### 2026-12-03 — run 1 (steps 1–8)

* Stage start `3495118`. Gate: stages 140, 150, 160 `COMPLETE`. Baseline: 437 passed.
* Before files made with PowerShell `>` before the first edit of `scope.py`: `writelog`
  (273 lines), `names` (0 undefined names), `api` (3 signatures, 73 instrument names OK,
  0 MISSING).
* `record.py` 57 lines, `frontend.py` 53, `autocal.py` 399. `scope.py` 932 → 531 lines
  (−401), 24,339 bytes. 437 passed after step 3 and after steps 4–5.
* Deviations:
  * Steps 4 and 5 for the calibration code in one edit: `autocal.py` was written with the
    cleanup (`found` holds the level, `_clamp_fine` in `_match_branches`,
    `_clamp_fullscale`, no `_find_signals`, `numpy` at the top).
  * A fourth delegate, `Scope._match_fullscale`. The test
    `test_match_fullscale_falls_back_to_the_nominal_slope` replaces `scope._phase_amplitudes`
    and calls `scope._match_fullscale`. Thus every `autocal` step calls
    `scope._phase_amplitudes()` through the object.
  * `.llm/instruments/crosscheck/gain.py --coarse` (stage 145) set `device.scope.GAINS`.
    `gain_register()` now reads `device.frontend.GAINS`, so the patch goes there (one line,
    in the `.llm` commit; not run).
  * `open()`: `_load_user_files()` makes the empty object, then loads, for each file in the
    same order. The empty zero trim is now made after the `dds_scale` read. No effect: a
    failed `open()` closes the scope.
* Verification: `writelog`, `names` and `api` after files byte-identical (`cmp` prints
  nothing). 437 passed in 12.82 s; 437 passed in 12.05 s with `usb.core.find` finding no
  device (I-03). I-01 grep: no match. `find src -name '*.py' -size +40k`: nothing.
  `git diff 3495118 -- tests`: empty. No `_find_signals` in `src/`, no `AMPLITUDE_RANGE`
  in `scope.py` or `autocal.py`, no `getattr(self.transport`.
* I-06 review: `timing.py` `GAINS`: stage 145 verified 5 mV/div (±0.35 %), so
  `ASSUMPTION:` stays only for index 0 (2 mV/div, G-15). Window: `after` verified (stage
  100); `ASSUMPTION:` for `WINDOW_PRE_TICKS` and the `before` margin. `frontend.py`: relay
  bits with bit 7, DC verified (stage 135), `ASSUMPTION:` only for AC (G-07);
  `RELAY_KEEP_MASK` has its explanation. Not in this stage, not changed: the 3 labels in
  `generator.py` and `WAKE_WRITES` in `transport.py`.

## Mandatory actions for the next run

* None.

## Optional fixes

* None.

## Open questions

* ASSUMPTION: the 380-line target. On 2026-11-29 the move gives about 480 lines (the
  synthesis estimated 400; the count of what stays gives more). Stages 140–160 add code
  to `scope.py`. If the result is more than 550 lines, say so here and
  propose the next cut (for example, `initialize_frontend()` and `_route()` to
  `frontend.py`).
  Result: 531 lines (−401), not more than 550: no next cut is necessary.
