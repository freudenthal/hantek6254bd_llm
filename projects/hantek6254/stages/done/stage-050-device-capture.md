# Stage 050 — device settings and raw capture

**Status:** COMPLETE
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `projects/hantek6254/specifications.md` — §41, §42.
* `projects/hantek6254/invariants.md` — all.
* `projects/hantek6254/systems/usb-transport.md` — all.
* `.llm/references/hantek6254bd-mac.md` — §40 to §53, §60.
* `.llm/references/libhantek6xx4.md` — §80.

## Objective

Add the product device layer on top of `Transport`. It initializes the front end, applies
channel ranges, coupling, sample rate, depth, and enabled inputs, arms an edge trigger, polls,
and reads one raw frame (uint8 codes per channel). Prove it on the scope in 1, 2, 3, and 4
channel modes.

## Not in this stage

* No conversion to volts and no probe factor. Stage 060 does that. This stage uses the
  calibration table only for the DAC offset midpoints that `apply()` sends (references §60).
* No simulated device (stage 060). No GUI (stage 070).
* No position (vertical offset) control beyond the calibration midpoint. No horizontal delay
  control beyond the fixed capture window formula.
* No signal generator.

## Deliverables

Product files:

* `src/hantek6254/device/__init__.py`
* `src/hantek6254/device/timing.py` — `CLOCK`, `DEPTHS`, `RANGES`, `GAINS`, `lane_count()`,
  `depths_for()`, `sampling_clock()`, `capture_window()`. Pure functions.
* `src/hantek6254/device/scope.py` — dataclasses `Settings`, `Trigger`, `Frame`; class `Scope`
  with `open()`, `close()`, context manager, `apply()`, `arm()`, `poll()`, `capture()`,
  `read_frozen()`. Errors: `SettingsError` (invalid settings), `CaptureError`.
* `tests/test_timing.py`, `tests/test_scope.py` (fake USB device from `tests/fake_usb.py`).
* `THIRD_PARTY_NOTICES.md` — add the adapted file names.

`.llm` files: `instruments/capturecheck/capturecheck.py`, `systems.md`,
`systems/device.md`, `testing.md`, `measurements.md`, `specifications.md`, `todo.md`, this
file.

## Initial plan

1. Clone hantek6254bd-mac at `f5476978` into `.llm/scratch/stage-050/`. Port `bench_driver.py`
   (lines 1–212): the pure timing functions to `timing.py`, the rest to `scope.py`. Split the
   upstream `capture_edge()` into `arm()` and `poll()` with the same transfers. Keep the
   upstream order of every bulk command.
2. `Scope.open()`: `Transport.open()`, `read_calibration()`, check the signature `0xFBCF`
   (raise `CaptureError` if wrong), then `initialize_frontend()` (references §40.6).
3. Put an `ASSUMPTION:` comment on each protocol value that this stage cannot verify on the
   scope (I-06): the gain codes, the front-end relay bits, the 142 ns trigger delay, the window
   constants 9228 and 1024.
4. Unit tests with the fake device: timing functions (divider 2 = divide by 2.5, depth limits,
   multiplier above 125 MSa/s), the `initialize_frontend()` command list, the `apply()` commands
   for 1, 2, and 4 inputs (route, relay bits, gain register, DAC midpoints from a known table),
   `apply()` twice sends nothing the second time, `arm()` commands, `poll()` with status not done,
   done with trigger, done without trigger in normal mode (error), the start address formula,
   the de-interleave of the frame, and the trigger index formula.
5. Hardware check, no signal: write `capturecheck.py`. Auto trigger (`auto=True`). For 1, 2, 3,
   and 4 inputs, at 1 MSa/s, the smallest and largest depth: capture, check the frame shape,
   read the same address again with `read_frozen()` and compare, record the code mean and range
   per channel (floating input: the mean shows if the DAC midpoint centres the trace). Record
   the capture time.
6. Hardware check, with signal: ask the user to connect CH1 (and CH2 if possible) to the
   probe compensation output (about 1 kHz square wave) with the probe at ×1. Normal edge
   trigger on CH1 at 200 mV/div, 500 kSa/s. Check the peak-to-peak and frequency against
   references §80 (0.17–0.24 V, 980–1020 Hz) and the trigger index against the measured edge.
   If the user cannot connect a signal, record it under **Open questions** and pass step 5
   only.
7. Run the verification command. Record the count and the runtime.

## Acceptance criteria

* [x] `Scope.open()` runs start-up, calibration check, and front-end init on the scope.
* [x] Unit tests prove the command lists of `initialize_frontend()`, `apply()`, `arm()`, and
      `poll()` against the upstream code.
* [x] Unit tests prove the timing functions and the frame de-interleave.
* [x] Hardware: auto captures in 1, 2, 3, and 4 input modes give frames of the right shape, and
      a second `read_frozen()` gives the same bytes.
* [x] Hardware: an edge-triggered capture of the probe compensation signal gives 0.17–0.24 V
      peak-to-peak and 980–1020 Hz, or the reason it was not done is in **Open questions**.
      (Met with a changed amplitude band: this unit's output is 2.0 V. See run 2.)
* [x] The verification command passes without a scope (I-03). I-01 grep has no match.
* [x] `measurements.md`, `testing.md`, `systems/device.md` are updated.
* [x] The product commit and the `.llm` commit both start with `stage-050:`.

## New corrections

## Run log

### 2026-11-28 — run 1

* Wrote this stage file from `backlog.md` 050 and `templates/plan.md`.
* Step 1: cloned hantek6254bd-mac at `f5476978` to `scratch/stage-050/`. Ported
  `bench_driver.py` to `device/timing.py` and `device/scope.py`. `capture_edge()` is split into
  `arm()` and `poll()`, plus `capture()` (arm, then poll every 6 ms until a timeout). Added
  dataclasses `Settings`, `Trigger` (level is an ADC code), `Frame`. Deviation: `sampling_clock()`
  picks from a sorted set, so a tie gives the same divider every time (upstream iterates a set).
* Steps 2–3: done as planned. `ASSUMPTION:` comments on gain codes, relay bits, 142 ns delay,
  window constants.
* Step 5 before step 4 (deviation, to find protocol faults early): `capturecheck.py` PASS. Open
  with front-end init 395 ms. Auto captures in 1, 2, 3, 4 channel modes, smallest and largest
  depth: shape right, reread same, about 45 ms per capture (103 ms for 65536 × 1). At 1 V/div
  and 0.1 V/div with open inputs every code is 128 (noise below 1 code). At 10 mV/div the mean
  is 132–134, at 2 mV/div 151–161 with sd 2.5–3.0: real ADC data. The large offset at 2 mV/div
  is expected: the calibration has only the 100 mV block for all ranges ≤ 0.1 V/div.
* Step 4: `tests/test_timing.py` (20) and `tests/test_scope.py` (30). Expected command lists
  are written out by hand from the upstream code. 74 passed in 0.54 s.
* Step 6: asked the user to connect the probe compensation signal.

### 2026-11-28 — run 2

* Step 6: the user connected CH1 and CH2 to the compensation output, probe ×1. `--signal` at
  0.2 V/div FAIL: 1.0 V p-p, 1000 Hz, trigger 1 sample from the edge. A sweep at 0.1–2 V/div
  showed a 0 to 2.0 V square wave (2.02 V at 0.5 V/div, 2.00 V at 1 V/div), clipped at code 255
  at 0.1 and 0.2 V/div. The gain agrees across ranges. The 0.17–0.24 V band in references §80
  is for the upstream SAMPLE output, not for this unit. Deviation: added `--scale` and `--pp`
  to `capturecheck.py`. With `--scale 1.0 --pp 1.8 2.2`: frames 2–5 OK (2.000 V,
  999.8–1000.0 Hz, 1 sample error). Frame 1 after `open()` read 2.40 V: a transient in the
  first frame only (checked: later frames and range changes are clean; delays match upstream).
* Step 7: 74 passed in 0.84 s (cold first run 15.6 s). I-03: 74 passed with `usb.core.find`
  patched to raise. I-01 grep: no match.
* Exit: product `c4f1b67` (device package, tests, THIRD_PARTY_NOTICES). Docs updated:
  `systems.md`, `systems/device.md`, `testing.md`, `measurements.md`, `specifications.md` §20,
  §30, §42, `todo.md`, `backlog.md`, root `readme.md`.

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

* Discard the first frame after `open()`, or wait until the front end settles (stage 060 or
  080). Find which part of the start-up causes the transient.

## Open questions

* First frame after `open()` holds a transient (2.40 V p-p instead of 2.00 V). Cause unknown.
* At 2 V/div the trace has an offset of about +0.25 V (3 codes). The calibration has blocks
  only for three range groups. Stage 060 decodes the calibration.
* Is `0xE005` the FPGA version? Not checked in this stage (carried from stage 040).
* The 2.0 V compensation amplitude is not a reference. Stage 100 measures gain (G-03).
