# Stage 150 — Calibration file safety and device-layer hardening

**Status:** NOT STARTED
**Updated:** 2026-11-29
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `todo.md`, `corrections.md` (C-01, C-02).
* `known-gaps.md` G-16.
* `invariants.md` I-01, I-03.
* `systems/device.md` "Files" (the `calibration.py` line) and "Inputs and outputs" (the
  stage 105, 106 and 135 paragraphs: zero trim, gain match, volts correction).
* `testing.md` §10 Verification method, and the §20 rows of `test_calibration.py` and
  `test_scope.py`.
* `stages/done/stage-140-generator-trim.md` Deliverables (what stage 140 added to
  `calibration.py` and `scope.py`).
* Product: `device/calibration.py` (`GainMatch.from_json/save/load`, `ZeroTrim`,
  `VoltsCal` with the `GeneratorTrim` of stage 140, `default_*_path()`), `device/scope.py`
  (import block, `open()`, `validate()`, `apply()`, `_match_fullscale()`, `poll()`),
  `analysis/records.py` (`Record.save()`: the atomic write to copy), `tests/fake_usb.py`,
  `tests/test_scope.py` (`make_scope()`, `writes()`).

Boot read: about 36 KB (the `.md` files; product code is read at the step that needs it).

## Objective

Make the three per-unit calibration files (`zero-trim.json`, `gain-match.json`,
`volts-cal.json`) safe to save and load, with one save path and one load policy. Fix the
`FULL_SCALE_STEP` `NameError` (G-16). Close three device-layer error-path gaps: the rate
lower bound, the half-updated `apply()` state, and short status replies. The normal USB
write sequence stays byte-identical (C-02), and the user's current files still load.

## Not in this stage

* The error type of `Scope.open()` for a damaged file and the GUI retry loop (G-17, stage
  160). In this stage `Scope.open()` still turns every `CalibrationError` into
  `CaptureError`.
* `README.md` (stage 210).
* The GUI calibration status (stage 170). The split of `scope.py` (stage 190).
* Changes to `GeneratorTrim` limits or to `set_generator()` (stage 140 owns them).
* A new file format or version. A NaN check on the generator values (backlog).
* A lint tool (`ruff`, `pyflakes`): it adds a dependency (the user decides).

## Deliverables

* Product (4 files):
  * `device/calibration.py`:
    * One atomic write helper (for example `_atomic_write(path, text)`): make the parent
      folder, `tempfile.mkstemp` in the same folder, write, `os.replace`, remove the
      temporary file on error. Copy the pattern of `Record.save()`. `GainMatch.save`,
      `ZeroTrim.save` and `VoltsCal.save` use it (today: `path.write_text`, lines 390-393,
      455-458, 534-537).
    * One load policy for the three classes (a small base class or one helper): missing
      file gives an empty object; a file of another device gives an empty object; a file
      that is not a JSON object, or any parse or check error, raises
      `CalibrationFileError`. Catch `ValueError`, `KeyError`, `TypeError`,
      `AttributeError` in all three (today `ZeroTrim.load` and `VoltsCal.load` do not catch
      `AttributeError`, lines 469, 548).
    * `CalibrationFileError(CalibrationError)` with a `path` attribute. The message keeps
      today's text ("Zero trim file <path> is damaged: ...").
    * One channel check (for example `_channel(ch)`: `type(ch) is int` and `0 <= ch <= 3`)
      for every channel field of the three files. Today `GainMatch` (line 361, 371) and
      `ZeroTrim` (line 450) accept `1.0` and `true`.
    * `ZERO_TRIM_LIMIT = 0x4000`: `ZeroTrim.from_json` refuses a step with
      `|s| > ZERO_TRIM_LIMIT` (today unbounded, line 452; `dac_offset()` clamps it later).
    * The module text: factory table, amplitude table, gain match, zero trim, volts
      correction, generator trim, and the three file names in `%LOCALAPPDATA%\hantek6254`.
    * Keep the public names, the JSON formats, the versions, and `VoltsCal.generator`.
  * `device/scope.py`:
    * Import `FULL_SCALE_STEP`. Annotate `_match_fullscale()` `-> float` (it returns
      `per_code`).
    * `validate()`: compute `capture_window(depth, lanes, rate)` with the actual rate.
      Raise `SettingsError` if `before` or `after` is more than `0xFFFFFFFF`. Today
      `apply()` packs it with `<I` after the route and relay writes, so a low rate gives
      `struct.error` after a half write (depth 4096: below about 89 Sa/s).
    * `apply()`: set `self.settings = None` just after `old = self.settings`, before the
      first write. Any failure then forces a full resend at the next `apply()`.
    * `poll()`: check the reply lengths. A status reply shorter than 1 byte, or an address
      reply shorter than 5 bytes, raises `CaptureError("Short status reply: n bytes")` or
      `CaptureError("Short address reply: n bytes")`. Any exception after the status read
      leaves `self._armed` as `None` (`try`/`finally`).
  * `tests/test_calibration.py`: atomic save, load policy, channel check, step limit.
  * `tests/test_scope.py`: fallback slope, rate bound, retry after a write error, short
    replies.
* Scratch (`.llm/scratch/stage-150/`, deleted at the close):
  * `writelog.py`: the C-02 write log. Insert `<workspace>\hantek6254\tests` into
    `sys.path` (from `__file__`, `parents[3]`). In a temporary folder, save a
    `ZeroTrim` (device `"DSO 6000 V1.00"`: CH1 1 V/div multiplier 1 +40; CH1 0.5 V/div
    multiplier 8 −12), a `GainMatch` (`fullscale {(0, 7, 1): 20}`,
    `inputs {(0, 0): [0, -3]}`, `branch {1: [1, -2, 3, 0, 0, 0, 0, 0]}`) and a `VoltsCal`
    (CH1 1 V/div 1.04, CH1 0.5 V/div 0.98). Build `Scope` on
    `Transport(backend=object(), finder=finder_for(scope_device()), sleep=no-op)` with the
    three paths, a no-op sleep and a counting clock. Then: `open()`; `apply` B =
    `Settings((0.5,)*4, ("DC","AC","DC","DC"), 1e9, 4096, (0,))`; `apply` A =
    `Settings((1.0,)*4, ("DC",)*4, 1e6, 4096, (0,1,2,3))`;
    `arm(Trigger(source=0, level=150, auto=False))`; add the bulk replies `bytes([3])`,
    `struct.pack("<HHB", 0x9000, 0xB000, 5)`, `bytes(16384)`; `poll()` returns a `Frame`.
    Print `repr()` of each `dev.log` entry, one line each. (A dry run on 2026-11-29 on
    commit `e011c2e` gave 275 log entries.)
  * `calcheck.py`: for each of the three classes, read the `device` value from the user's
    file at `default_*_path()`, call `load(path, device)`, and assert `len(...) > 0`. It
    only reads. It never calls `save`.
* Records: `known-gaps.md` (G-16 to `known-gaps-closed.md`), `systems/device.md`,
  `testing.md` §20, the measurements shard (see Mandatory actions), `todo.md`.

## Initial plan

1. Boot. Check that stage 140 is COMPLETE in `todo.md`. Baseline `uv run pytest -q` in
   `hantek6254\`.
2. Before any product edit: write `writelog.py` and `calcheck.py` with the Write tool
   (C-01). In `hantek6254\` run
   `uv run python -B -I ..\.llm\scratch\stage-150\writelog.py > ..\.llm\scratch\stage-150\writelog-start.txt`
   and `uv run python -B -I ..\.llm\scratch\stage-150\calcheck.py`.
3. `FULL_SCALE_STEP` import, the annotation, and the fallback test (G-16).
4. `calibration.py`: atomic save, load policy, `CalibrationFileError`, channel check, step
   limit, module text. Tests.
5. `scope.py`: rate bound in `validate()`, `settings = None` in `apply()`, short replies and
   `_armed` in `poll()`. Tests with `fake_usb`.
6. `uv run pytest -q`; the same with `usb.core.find` finding no device (I-03); the I-01 grep.
   Run `writelog.py` again into `writelog-end.txt` and compare byte for byte
   (`cmp` in Git Bash or `fc.exe /b`). Run `calcheck.py` again.
7. Records. Commit the product, then `.llm`. Do not push.

## Acceptance criteria

* [ ] `scope.py` imports `FULL_SCALE_STEP` and `_match_fullscale()` is annotated
      `-> float`. A test with equal amplitudes (`_phase_amplitudes` replaced by a constant)
      gives `per_code == FULL_SCALE_STEP` and a code within `FULL_SCALE_LIMIT`, with no
      `NameError`.
* [ ] One atomic save path for `GainMatch`, `ZeroTrim` and `VoltsCal`. A parametrized test
      makes the write fail (`os.replace` raises `OSError`): the old file is byte-identical
      and no temporary file stays in the folder, for each class.
* [ ] One load policy: a file holding `[]`, `null` or `"x"` raises `CalibrationFileError`
      with `path` set, for all three classes (parametrized test). A missing file or another
      device gives an empty object. The existing round-trip and damaged-file tests pass
      unchanged, and `Scope.open()` still raises `CaptureError` for a damaged file
      (`test_damaged_zero_trim_raises_and_closes`, `test_damaged_file_stops_open`
      unchanged). The module text lists the six contents and the three file names.
* [ ] `ZeroTrim` refuses a step with `|s| > 0x4000`, and all three classes refuse a channel
      of `1.0` or `true`, with `CalibrationFileError` (tests). `calcheck.py` loads the three
      files in `%LOCALAPPDATA%\hantek6254` with the new checks, each not empty, before and
      after the change.
* [ ] `Scope.validate()` raises `SettingsError` for depth 4096 at 10 Sa/s, and the fake
      device logs no USB write (test).
* [ ] After a scripted TransportError on the first relay write of a channel-only change, a
      second identical `apply()` resends the route (`0x3A`, `0x3B`), the relays, and the
      gain register (test). A short status reply (0 bytes) and a short address reply
      (2 bytes) raise `CaptureError` with "Short ... reply" and leave `_armed` as `None`
      (tests).
* [ ] C-02: `writelog-end.txt` is byte-identical to `writelog-start.txt`. Only the
      retry-after-error path changed, so no bench check of the gain registers is needed.
* [ ] Verification passes: pytest count and time, I-03, I-01. Records updated; G-16
      closed.

## New corrections

## Run log

## Mandatory actions for the next run

* Stage 140 must be COMPLETE first: it adds `GeneratorTrim` and `VoltsCal.generator` to
  `calibration.py` and the trim to `set_generator()` in `scope.py`. If it is not, stop and
  ask the user. Stage 150 does not need stage 145. If the boot protocol picks 145 first,
  run 150 first only if the user says so.
* The line numbers in this file are from commit `e011c2e` (stage 135). Stage 140 moves
  them. Find the code by name.
* Do step 2 before you edit any product file. If `writelog-start.txt` is made after an
  edit, the C-02 check proves nothing.
* No bench. Do not open USB. Do not write the user's files in `%LOCALAPPDATA%\hantek6254`;
  `calcheck.py` only reads them. On 2026-11-29 they held 138 zero trim steps (−123 to
  −49), 12 gain match full-scale entries, and 46 volts factors. After stage 140 the volts
  file can also hold `generator`.
* If `calcheck.py` fails before the change, stop and ask the user (the files are not
  valid now). If it fails only after the change, a new check is too strict: change the
  check, not the user's file.
* If the two write logs differ outside the retry path, stop. Find the cause and fix it. If
  the normal path must change, ask the user: C-02 then needs a bench check that each gain
  register still acts (for example fine gain ±63 → ±0.77 %).
* The refactor must keep the 140 tests in `tests/test_volts_cal.py` green with no change.
* To fail one relay write in a test, wrap `dev.write` of the fake device and raise
  `usb_error(-1)` once for data `8, 0, b0, b1, b2, b3, 1, 0` (relay bytes are not 0; an
  ADC SPI write also starts with `8, 0` but byte 2 is 0).
* I-03: run the suite with `usb.core.find` patched to return `None` (a scratch wrapper that
  patches it and calls `pytest.main(["-q"])`), as in stage 135. I-01:
  `git grep -i -E "HTHardDll|HTSoftDll|Hantek6000B.*\.sys"` in `hantek6254\` gives no code
  match.
* Measurements: stage 138 splits `measurements.md` into `measurements/` with an index.
  Write the verification row in the shard that the index names for this stage range.
  ASSUMPTION: the shard exists after stage 138.
* Baseline on 2026-11-29 before stage 140: 322 passed in 10.42 s. Stage 140 adds tests, so
  use the count from step 1.
* Stage 190 uses the same `writelog.py` script. The scratch folder is deleted at the
  close, so write any change to the script in the run log.

## Optional fixes

* Export `CalibrationFileError` from `device/__init__.py` (one more file; stage 160 can
  import it from `device.calibration`).

## Open questions

* ASSUMPTION: `0x4000` DAC steps is far above any real zero trim (the measured steps are
  −123 to −49). If a future scope needs more, raise the limit.
