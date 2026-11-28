# Stage 060 — calibration decode and simulated device

**Status:** COMPLETE
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `projects/hantek6254/specifications.md` — §42.
* `projects/hantek6254/invariants.md` — all.
* `projects/hantek6254/systems/device.md` — all.
* `.llm/references/hantek6254bd-mac.md` — §53, §60.

## Objective

Decode the factory calibration table into a product object. Convert raw frames to volts and
time. Add a simulated device with the same interface as `Scope`, so the GUI (stage 070) and the
tests can run with no scope.

## Not in this stage

* No gain correction. The table holds offsets only (references §60). Gain accuracy is stage
  100 (G-03).
* No software offset correction (for example the +0.25 V at 2 V/div). Record it only.
* No fix for the first-frame transient after `open()` (stage 050 optional fix).
* No `.hk6254` record load or save (stage 090). No GUI (stage 070).

## Deliverables

Product files:

* `src/hantek6254/device/calibration.py` — `Calibration` (parse 1154 bytes, signature check,
  `midpoint()`, used-word check), `CalibrationError`. `Scope` uses it.
* `src/hantek6254/acquisition/__init__.py`
* `src/hantek6254/acquisition/decode.py` — `codes_to_volts()`, `volts_to_code()`,
  `time_axis()`, `Waveform`, `decode(frame, probes)`.
* `src/hantek6254/acquisition/simulated.py` — `SimulatedScope` and signal functions.
* `src/hantek6254/acquisition/interface.py` — `ScopeDevice` protocol that both devices meet.
* `tests/test_calibration.py`, `tests/test_decode.py`, `tests/test_simulated.py`; update
  `tests/test_scope.py`.

`.llm` files: `instruments/voltcheck/voltcheck.py`, `systems.md`, `systems/device.md`,
`systems/acquisition.md`, `testing.md`, `measurements.md`, `specifications.md`, `todo.md`,
this file.

## Initial plan

1. `Calibration.from_bytes(data)`: 577 LE uint16, word 576 = `0xFBCF`, else
   `CalibrationError`. `midpoint(channel, volts_per_div, adc_inputs)` as references §60.
   `missing()` lists the used words (blocks 60, 96, 132, pairs 0–5) that are `0xFFFF`.
   `Scope.open()` uses it and keeps the `CaptureError` for a bad signature. Remove
   `calibration_midpoint()` from `scope.py`. The stage 050 command tests must still pass.
2. `decode.py`: volts = `(code - 128) * volts_per_div * probe / 25` (references §53).
   `time_axis(frame)`: `(k - origin) / rate`, origin = trigger index or `depth // 2`.
   `Waveform` holds channels, volts arrays (numpy float64), time array, rate, triggered, and a
   clipped flag per channel (any code 0 or 255). `volts_to_code()` for trigger levels.
3. `ScopeDevice` protocol: `open`, `close`, context manager, `apply`, `arm`, `poll`,
   `capture`, `read_frozen`, and the attributes `settings`, `channels`, `rate`, `depth`.
4. `SimulatedScope(signals=None, seed=0, noise_codes=0.3)`. Uses `Scope.validate()` and
   `sampling_clock()`, so the settings rules are the same. Default signals: CH1 0 to 2 V square
   at 1 kHz (as the scope's compensation output), CH2 1 V sine at 2.5 kHz, CH3 0.5 V triangle
   at 500 Hz, CH4 0 V. Each capture starts at a random phase. Trigger: the first crossing at
   or after sample `depth // 2` of a longer window; the frame is cut so that the trigger index
   is near `depth // 2`. Auto without an edge gives an untriggered frame. Normal without an
   edge: `poll()` gives `None`, so `capture()` times out. AC coupling removes the window mean.
   Codes are rounded and clipped to 0–255.
5. Unit tests: calibration parse, signature error, midpoints, `missing()`; decode values by
   hand; time axis with and without trigger; clipping flag; the interface test (both classes
   meet `ScopeDevice` and have the same public method signatures); simulator rules (shape,
   trigger index on the edge for rising and falling, auto, normal timeout, AC, clipping, the
   same frames for the same seed).
6. Hardware check `voltcheck.py`: decode the real table (no missing word expected) and print
   the midpoints. Capture the compensation output at 0.5 and 1 V/div, decode to volts, and
   check low level 0 ± 0.1 V, high level 2.0 ± 0.1 V, 980–1020 Hz. Discard the first frame
   after `open()`. `--simulated` runs the same checks on `SimulatedScope`. If the probe is not
   connected, record it under **Open questions**.
7. Run the verification command, the I-03 check, and the I-01 grep. Record count and runtime.

## Acceptance criteria

* [x] `Calibration` parses the table, rejects a bad signature, and gives the references §60
      midpoints. `Scope` uses it, and the stage 050 command tests pass.
* [x] Unit tests prove the volts and time conversion and the clipping flag.
* [x] `SimulatedScope` and `Scope` meet `ScopeDevice` with the same public method signatures.
* [x] Unit tests prove the simulator settings rules, frame shape, trigger index, auto and
      normal modes, AC coupling, clipping, and repeatability.
* [x] Hardware: the real table has no missing used word, and the compensation output decodes
      to 0 ± 0.1 V and 2.0 ± 0.1 V at 0.5 and 1 V/div, 980–1020 Hz. Or the reason is in
      **Open questions**.
* [x] `voltcheck.py --simulated` passes.
* [x] The verification command passes without a scope (I-03). I-01 grep has no match.
* [x] Docs are updated. Both commits start with `stage-060:`.

## New corrections

## Run log

### 2026-11-28 — run 1

* Wrote this stage file from `backlog.md` 060 and `templates/plan.md`. Baseline: 74 passed in
  0.70 s.
* Steps 1–5 as planned. `Calibration` also has `uniform()` (for the simulator) and
  `to_bytes()`. The midpoint test moved from `test_scope.py` to `test_calibration.py`. The
  interface test compares method parameters, not return annotations (`__enter__` returns its
  own class). 100 passed.
* Step 6: `voltcheck --simulated` PASS. On the scope (probe still on the compensation output):
  PASS. No used calibration word is unset. 0.5 V/div: 0.000 V and 2.000 V (CH2 2.020 V); 1 V/div:
  0.000 V and 2.000 V; 999.8–1000.0 Hz.
* Step 7: 100 passed in 0.63 s. I-03: 100 passed with `usb.core.find` patched to raise. I-01
  grep: no match.
* Exit: product `30a979d`. THIRD_PARTY_NOTICES names `calibration.py`. Docs updated:
  `systems.md`, `systems/device.md`, new `systems/acquisition.md`, `testing.md`,
  `measurements.md`, `specifications.md` §20, §30, `todo.md`, `backlog.md`, root `readme.md`.

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

* The simulator does not pace frames in real time. The GUI (stage 070) must limit its poll
  rate, or a later stage adds a frame time to `SimulatedScope`.

## Open questions

* The +0.25 V offset at 2 V/div and the first-frame transient (stage 050) are still open. A
  software zero correction is not planned yet.
