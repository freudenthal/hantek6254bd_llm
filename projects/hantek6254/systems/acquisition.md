# hantek6254 — system: acquisition

**Updated:** 2026-12-04 (stage 250)
**Cap:** 40 KB.

## Files

* `hantek6254/src/hantek6254/acquisition/decode.py` — `codes_to_volts()`, `volts_to_code()`,
  `time_origin()`, `time_axis()`, `Waveform`, `decode()`.
* `hantek6254/src/hantek6254/acquisition/interface.py` — `ScopeDevice` protocol.
* `hantek6254/src/hantek6254/acquisition/simulated.py` — `SimulatedScope`, signal functions
  `square()`, `sine()`, `triangle()`, `constant()`, `DEFAULT_SIGNALS`.
* `hantek6254/src/hantek6254/acquisition/__init__.py` — exports.
* `hantek6254/tests/test_decode.py`, `hantek6254/tests/test_simulated.py` — unit tests.
* `.llm/instruments/voltcheck/voltcheck.py` — hardware check (also `--simulated`).

## Responsibility

Turn a raw `Frame` into volts and time. Give a simulated device with the same interface as
`Scope`, for the GUI and the tests. The factory table has no gain correction. The volts
correction (stage 135, `decisions.md` §160) comes in the frame: `Frame.gains` holds the volts
factor of each channel at its range, and `decode()` multiplies the nominal scale by it. With
no `volts-cal.json` each factor is 1. No record file load or save (`systems/analysis.md`).

## Inputs and outputs

* `codes_to_volts(codes, volts_per_div, probe=1.0, gain=1.0)` → numpy float64:
  `(code - 128) * volts_per_div * probe * gain / 25`. `gain` is the volts factor (true volts /
  nominal volts). `volts_to_code(volts, volts_per_div, probe)` is the inverse of the nominal
  scale, not rounded and not clipped (use it for `Trigger.level`; `Scope.arm()` moves the
  level code by the volts factor, stage 135).
* `time_axis(frame)`: `(k - origin) / rate` seconds. Origin = `trigger_index`, or `depth // 2`
  if not triggered.
* `decode(frame, probes=(1, 1, 1, 1))` → `Waveform(channels, volts, time, rate, triggered,
  clipped)`. The volts of channel `ch` use `frame.gains[ch]`. `clipped[i]` is true if channel `i` has a code at or past its pair in
  `frame.clip_codes` (0 or 255 at stream gain 1024; stage 250, `decisions.md` §190): its
  volts are not valid there.
* `ScopeDevice` (runtime-checkable protocol): `open`, `close`, context manager, `apply`, `arm`,
  `poll`, `capture`, `read_frozen`, `set_generator` (stage 120); attributes `settings`, `channels`, `rate`, `depth`. `Scope`
  and `SimulatedScope` meet it with the same method parameters (unit test).
* `SimulatedScope(signals=None, seed=0, noise_codes=0.3, sleep, clock)`:
  * `signals`: 4 functions from a time array (s) to volts at the BNC. Default: CH1 0 to 2 V
    square 1 kHz (as the scope's compensation output), CH2 1 V sine 2.5 kHz, CH3 0.5 V
    triangle 500 Hz, CH4 0 V.
  * `apply()` uses `Scope.validate()`: the same settings errors and the same actual rate.
  * Each `poll()` makes a window of `2 × depth` samples at a random start time, adds Gaussian
    noise (`noise_codes`), removes the window mean for AC coupling, rounds, clips to 0–255.
    The first edge at or after sample `depth // 2` sets the frame, so `trigger_index` is
    `depth // 2`. No edge: auto gives an untriggered frame; normal gives `None`, so
    `capture()` times out with `CaptureError`.
  * `read_frozen(address)` gives the last frame again; another address raises `CaptureError`.
  * `calibration` is `Calibration.uniform()`. The same seed gives the same frames; `open()`
    starts the noise again from the seed. Frames have `gains` 1 (no volts correction) and `clip_codes` (0, 255).
  * `set_generator(settings)` checks the settings and keeps them in `generator`. The
    simulator has no generator output.
  * A poll returns at once: the simulator does not pace frames in real time.

## Depends on

* `hantek6254.device` (`systems/device.md`): `Frame`, `Settings`, `Trigger`, `Scope.validate`.
* numpy.
* Formulas: `.llm/references/hantek6254bd-mac.md` §53.
