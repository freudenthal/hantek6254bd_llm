# hantek6254 — system: device

**Updated:** 2026-12-04 (stage 250)
**Cap:** 40 KB.

## Files

* `hantek6254/src/hantek6254/device/timing.py` — `CLOCK`, `MEMORY`, `DEPTHS`, `RANGES`, `GAINS`,
  window constants, `lane_count()`, `depths_for()`, `divider_rate()`, `sampling_clock()`,
  `max_rate()`, `capture_window()`. Pure functions.
* `hantek6254/src/hantek6254/device/scope.py` — dataclasses `Settings`, `Trigger`, `Frame`;
  errors `SettingsError`, `CaptureError`; class `Scope` (life cycle, `_load_user_files()`,
  generator, ADC route, `apply()`, gains and offsets, `arm()`, `poll()`, `capture()`).
  Thin delegates to `autocal`: `calibrate_zero()`, `calibrate_gain()`, `_match_fullscale()`,
  `_phase_amplitudes()`. `start_address` and `trigger_index` stay importable here.
* `hantek6254/src/hantek6254/device/frontend.py` (stage 190, from `scope.py`) — `ADC_DELAY`,
  `RELAY_*` (with `RELAY_KEEP_MASK`), `DEFAULT_OFFSETS`, `OFFSET_COMMAND`, `relay_bits()`,
  `adc_mux()`, `gain_register()`. Pure functions.
* `hantek6254/src/hantek6254/device/record.py` (stage 190, from `scope.py`) — `CMD_STATUS`,
  `CMD_ADDRESSES`, `STATUS_*`, `FULL_MEMORY_OVERRUN`, `TRIGGER_DELAY_TICKS`,
  `start_address()`, `trigger_index()`. Pure functions.
* `hantek6254/src/hantek6254/device/autocal.py` (stage 190, from `scope.py`) — `ZERO_*`,
  `GAIN_*`, `INPUT_RATES`; `calibrate_zero(scope, ...)`, `calibrate_gain(scope, ...)`,
  `phase_amplitudes(scope, ...)` and their private steps. They call `scope.apply()`,
  `scope.capture()` and `scope._phase_amplitudes()` through the object (the model tests
  replace them); the DAC and gain state stays on the `Scope`.
* `hantek6254/src/hantek6254/device/calibration.py` — `Calibration`, `CalibrationError`,
  `block_start()` (stage 060); `AmplitudeTable`, `stream_channels()`, `gain_packet()`,
  `ZeroTrim`, `default_trim_path()`, `Calibration.codes_per_step()` (stage 105);
  `GainMatch`, `branch_errors()`, `fine_gain_writes()`, `default_gain_path()`, `BRANCH_PHASES`,
  `FULL_SCALE` (stage 106); `lane_order()`, `GainMatch.inputs`, 4-input `BRANCH_PHASES`
  (stage 107); `VoltsCal`, `default_volts_path()`, `VOLTS_FACTOR_LIMIT` (stage 135);
  `GeneratorTrim`, `GENERATOR_GAIN_LIMIT`, `GENERATOR_FREQUENCY_LIMIT`, `GENERATOR_ZERO_LIMIT`
  (stage 140); `CalibrationFileError`, `ZERO_TRIM_LIMIT`, `_UnitFile` (one `save()` with
  `_atomic_write()`, one `load()`) (stage 150).
* `hantek6254/src/hantek6254/device/generator.py` (stage 120) — `GeneratorSettings`,
  `GeneratorError`, `WAVES`, `FREQUENCY_MAX`, `OUTPUT_MAX`, `dds_scale()`, `frequency_word()`,
  `amplitude_word()`, `offset_word()`, `wave_points()`, `cmd_on_off()`, `cmd_control()`,
  `cmd_parameters()`, `cmd_download()`. Pure functions.
* `hantek6254/src/hantek6254/device/__init__.py` — exports.
* `hantek6254/tests/test_timing.py`, `hantek6254/tests/test_scope.py`,
  `hantek6254/tests/test_calibration.py`, `hantek6254/tests/test_generator.py`,
  `hantek6254/tests/test_volts_cal.py` (stage 135) — unit tests.
* `.llm/instruments/capturecheck/capturecheck.py` — hardware check.
* `.llm/instruments/accuracy/accuracy.py` — offset, gain, interleave, time base, and trigger
  index sweeps (stage 100).
* `.llm/instruments/gencheck/gencheck.py` — generator loopback checks (stage 120).

## Responsibility

Set the scope front end, ADC routing, sample rate, depth, and edge trigger. Arm, poll, and read
one raw frame of uint8 codes per channel. Port of hantek6254bd-mac `bench_driver.py`
(references/hantek6254bd-mac.md §40 to §53). It does not convert codes to volts and does not
apply a probe factor (stage 060). Position control: only the calibration midpoint. Stage 120:
set the signal generator output.

## Inputs and outputs

* `Scope(transport=None, sleep=time.sleep, clock=time.monotonic, zero_trim_path=None,
  gain_match_path=None, volts_cal_path=None)`. Default transport: `Transport()`. Context
  manager. A path of None gives an empty user file (no trim, no match, no correction).
* `open()`: `Transport.open()`, `read_calibration()`, `Calibration.from_bytes()` (a bad
  signature or size gives `CaptureError`), `initialize_frontend()` (references §46). Time on
  the scope: about 0.3–0.4 s. `scope.calibration` is the `Calibration` object.
* `Calibration.from_bytes(data)` (1154 bytes, word 576 = `0xFBCF`, else `CalibrationError`),
  `uniform(midpoint)`, `to_bytes()`, `midpoint(channel, volts_per_div, adc_inputs)` (references
  §60), `missing()` (used words that are `0xFFFF`; the scope's table has none).
* Stage 105: `open()` also reads the amplitude table (`Transport.read_amplitude_table()`,
  EEPROM `0x1B00`; a bad signature gives gain ×1, `amplitude.valid` False), makes
  `device_id` from the ID string, and loads the zero trim from `zero_trim_path` (constructor
  argument, None = no trim; a file of another device is ignored; a damaged file gives
  `CalibrationFileError` from stage 160, `CaptureError` before). `apply()` sends offset DAC = midpoint + trim(channel, range, multiplier)
  when it changes, and cmd `0x1E` with the stream gains of `AmplitudeTable.gain()` when they
  change (`decisions.md` §70, §80). `calibrate_zero(progress, channels)` measures the trim
  with the inputs open (raises `CaptureError` if an input is not at 0 V) and returns a
  `ZeroTrim` with `residual`. The GUI passes `default_trim_path()`.
* Stage 106: `Scope(gain_match_path=...)` loads a `GainMatch` (same rules as the zero trim).
  `initialize_frontend()` writes fine gains 0. `apply()` writes `0x55` =
  `GainMatch.fullscale_code()` and the branch fine gains for 1 and 2 ADC inputs (default 25,
  48, 63 and 0 without a match), and cmd `0x1E` from `stream_gains()`: ×1 for a matched
  channel unless the rest is ≥ 0.8 %, else the table ratio. `calibrate_gain(progress)` finds
  the signal channels and range groups (1.5–8 divisions), fits `0x55` from two points and one
  refinement against 25 MSa/s, fits the branch codes on the mean of all signal channels (3
  passes), measures the second input factor, and checks. `_phase_amplitudes()` is the dithered
  measurement (8 frames, offset DAC over one code, 8–30 µs from the edge). The GUI and
  `--zero-cal` pass `default_gain_path()`.
* Stage 107: `_route()` powers the ADC down around the `0x31` write (`0x0F` = `0x0200`, `0x31`,
  `0x0F` = 0), then writes `0x33` = 3, `0x55`, and the input select, and makes
  `_sync_adc_gain()` write the fine gains again. Lane order = `lane_order(channels)`: with 3
  channels the fourth lane samples the channel that is not enabled. `GainMatch.inputs`
  holds 4-input codes [even, odd] by (channel, ADC input); `codes(4, channels)` takes the
  codes of the channel on each input (else the mean of the other channels on that input,
  else 0). `calibrate_gain()` first runs `_match_inputs()`: each signal channel on each input
  that it can use (k channels below it), all usable ranges (`_scan_signals()`), target = the
  channel alone at 25 MSa/s, 3 passes, then a check in `input_residual`. A new run replaces
  the 1- and 2-input branch codes (no mean). File version 3; version 2 loads.
* Stage 150: `GainMatch`, `ZeroTrim` and `VoltsCal` share `_UnitFile`. `save()` writes a
  temporary file in the same folder, then replaces the file (a failure leaves the old
  file and no temporary file). `load()`: a missing file or a file of another device gives
  an empty object; a file that is not a JSON object, or a parse or check error, raises
  `CalibrationFileError` (a `CalibrationError` with `path`). Stage 160: `Scope.open()` lets
  it out as it is (it is not a `TransportError`) and closes the transport; a damaged
  EEPROM table still gives `CaptureError`. A channel field must be an int from 0 to 3
  (not 1.0 or true). A zero trim step must be within ±`ZERO_TRIM_LIMIT` (0x4000).
  `Scope._load_user_files()` loads the three files in `open()`.
* Stage 135 (`decisions.md` §160): `Scope(volts_cal_path=...)` loads a `VoltsCal`
  (`volts-cal.json`, `default_volts_path()`, same rules as the zero trim): the volts factor
  (true volts / nominal volts) by (channel, range index), each in `VOLTS_FACTOR_LIMIT`
  (0.85–1.2); factor 1 for a range with no entry. The factors come from a measurement
  against a reference (the FNIRSI meter, `crosscheck export`). `poll()` puts
  `VoltsCal.gains(ranges)` in `Frame.gains`; `arm()` sends the level code whose corrected
  volts are the nominal volts of `Trigger.level`. The scope settings do not change.
* Stage 140: `VoltsCal.generator` is an optional `GeneratorTrim(offset_gain, offset_zero,
  amplitude_gain, frequency_gain)` (true / set; gains 0.85–1.2, frequency 0.999–1.001,
  |offset_zero| ≤ 0.1 V). `set_generator()` passes it to `cmd_parameters()`, which sends
  the set value that gives the true value; `Scope.generator` keeps the set values.
* `Settings(ranges, coupling, rate, depth, channels)`. `ranges` are volts per division from
  `RANGES` (2 mV to 10 V). `coupling` is `"DC"` or `"AC"`. `channels` is a sorted tuple of
  0-based inputs. `depth` must be in `depths_for(lane_count(channels))`.
* `validate(settings)` raises `SettingsError` for a bad setting, also for a capture window
  of more than 0xFFFFFFFF clock ticks at the actual rate (depth 4096: below about 89 Sa/s;
  stage 150). `apply(settings)` sends only the changed parts and returns the actual sample
  rate. A second call with the same settings sends nothing. `apply()` sets `settings` to
  None before its first write, so after a failure the next call sends all (stage 150).
* `Trigger(source, falling, level, auto)`. `level` is an ADC code (128 = centre, 25 codes per
  division). `auto=True` gives a frame without a trigger event.
* `arm(trigger)` starts a capture. `poll()` returns `None` if the capture is not done, else a
  `Frame`. In normal mode, done without a trigger raises `CaptureError`. A status reply of
  less than 1 byte or an address reply of less than 5 bytes raises `CaptureError`
  ("Short status reply: n bytes", "Short address reply: n bytes"). After the status read,
  only "not ready" keeps the capture armed; an exception leaves it not armed (stage 150).
* `capture(trigger, timeout=3.0, interval=0.006)`: arm, then poll until a frame or a timeout
  (`CaptureError`).
* `read_frozen(address)` reads the frozen record again from a start address. It gives the same
  bytes as the frame (stage 050 hardware check).
* `Frame(data, channels, rate, depth, triggered, trigger_index, start_address, settings,
  gains, clip_codes)`. `gains` is the volts factor of each channel at its range (1 with no
  correction). `clip_codes` (stage 250) is the (low, high) code pair of a saturated ADC for
  each channel 0–3, from the stream gains that were sent last (`clip_codes(gains,
  stream_channels(...))`); (0, 255) at gain 1024 (`decisions.md` §190).
  `data` holds one `bytes` object per enabled channel. `trigger_index` is the first sample
  at or after the trigger edge (stage 100, `decisions.md` §60).

## Behaviour on the scope (stage 050)

* Stage 090: in a full-memory record (depth × lanes = 65536) the scope writes 8 bytes after the
  reported end address. These overwrite the oldest bytes. `start_address()` starts such a record
  at `end_addr + FULL_MEMORY_OVERRUN` (8). Before the fix, the first 8 bytes were the newest
  data (a false edge, frequency 8–10 % high). Measured with 1 and 4 lanes at 3.2–125 MSa/s.
  hantek6254bd-mac does not do this.
* Stage 100: `trigger_index(trigger_addr, end_addr, start, phase, lanes, rate, after_ticks,
  falling, multiplier)` = ceil(`(end − start) / lanes` − post + offset − delay). Post =
  `after_ticks × rate / CLOCK` samples. Offset = `(7 − phase) % (8 // lanes)`; with 2 lanes
  and multiplier 2: `(1 − phase % 2) + 2 × [bit 3 of end − trigger − post bytes is 0]`. Delay
  = `TRIGGER_DELAY_TICKS` (27 rising, 28 falling) × rate / CLOCK. Error against the edge
  crossing: −1.00 to +0.93 samples at 1.56–250 MSa/s; −2.3 to +2.5 at 500 MSa/s and 1 GSa/s.
  The upstream formula (trigger address, 142 ns) was up to 8 samples off: the trigger
  address is one group early or late in some captures.
* Stage 100 accuracy (`measurements.md`): gain correct at 0.5–10 V/div up to 250 MSa/s;
  amplitude −6.1 % at 1 GSa/s and odd/even mismatch at 500 MSa/s (G-06); zero level error
  at ≤ 20 mV/div and at 0.2 and 2 V/div (G-05); time base within 0.0004 %.

* The first frame after `open()` holds a transient. Stage 200 (`capturecheck --first`, 5
  cycles, compensation output at 1 V/div): frame 1 Vpp 10–16 % high against frame 2. Later
  frames, and frames after a range change, are clean. The upstream delays are the same.
  `Scope` keeps the frame; the GUI worker drops it (`systems/gui.md`) and `capturecheck
  --signal` discards one frame.
* Without a zero trim: at 2 V/div the trace has an offset of about +3 codes. At 2 mV/div an
  open input sits about 1 division above centre: the calibration has only one block for all
  ranges ≤ 0.1 V/div. The zero trim corrects this (stage 105, G-08 for the rest).
* Stage 105: cmd `0x1E` = 4 stream gains (×1024) and offsets; the FPGA truncates after the
  multiply. Streams: 4 ADC inputs = lanes; 2 inputs = 0, 1 first input and 2, 3 second; 1 input
  = 4 interleaved phases. Amplitude with the table ratio: within −0.2 to +2.6 % at 500 MSa/s
  and 1 GSa/s. Stage 106: cmd `0x1E` cannot correct below 0.8 % (it acts on the 8-bit codes);
  the gain match uses `0x55` and the fine gains: within 0.5 %, core spread ≤ 0.6 code (G-09).
* Stage 107: without the power-down, each route to 2 ADC inputs starts in one of two states
  (branch errors ×1 or ×1.2); the power-down gives one state. The power-down clears `0x33`
  (fine gains have no effect) and `0x55`. With 4 ADC inputs, inputs 2–4 read +0.2 to +0.9 %
  against input 1 (depends a little on the channel and the coarse gain); the odd branch of
  input 1 reads +0.2 to +0.55 %. A channel on two ADC inputs (upstream 3-channel order) read
  1 % high (CH3).
* Stage 250: the FPGA gives floor((code × gain + offset) / 1024) and clamps it to 0–255
  (`limit_codes()`). This unit's table gains at 0.5 V/div: 1107 (1 GSa/s), 1040 and 1052
  (500 MSa/s, bare `Scope`); with the user files 1024 and 1034. A saturated input gives 0
  and 255 there. Forced gains 1000 and 960 give 3/252 and 8/247 (also at 25 MSa/s: cmd
  `0x1E` acts with 4 ADC inputs too).

## Signal generator (stage 120)

* `Scope.set_generator(GeneratorSettings)`: validate, then send only what changed since the
  last call (parameters trimmed by `volts_cal.generator`, stage 140): `cmd_control(0)` (first call), `cmd_parameters()` (frequency, amplitude, offset,
  wave; also at each switch on), the wave download (wave or duty changed), on/off. The
  first call after `open()` sends all; a first call with `enabled=False` sends off.
* `GeneratorSettings(wave="sine", frequency=1000, amplitude=1.0, offset=0.0, duty=0.5,
  enabled=False)`. Waves sine, ramp, square, dc. 0 < f ≤ 25 MHz; amplitude 0–3.5 V (peak);
  amplitude + |offset| ≤ 3.5 V (DC: |offset|); duty 0.01–0.99.
* `open()` sets `dds_scale` (EEPROM `0x15E0`, read in the start-up) and `fpga_version`. It
  sends no generator command: the output keeps the state of the last session. (The GUI
  worker sends the panel settings after each open, stage 125.)
  `generator` is None (not known) after `open()` and `close()`.
* `SimulatedScope.set_generator()` validates and keeps the settings; no output.
* Measured with no trim (stage 130 meter, stage 200 `gencheck sweep --raw`): DC and offset
  1.0695 × set + 11.3 mV; amplitude −3.7 to −8.4 %; frequency +244 ppm (G-12, closed by
  stage 140).
* With the trim (stage 140, against the meter): DC −1.8 to +2.6 V within −1.0 to +2.0 mV;
  square 0.05 Hz −0.29 to −0.51 %; frequency within 1 ppm. Stage 200 `gencheck sweep`
  (Hantek CH1 with the volts correction): amplitude +0.57 to +0.76 % (100 mV −2.2 %),
  offset −2.6 to −13.2 mV, DC −8.2 to −15.9 mV, frequency −67 to +318 ppm up to 10 MHz.
* The amplitude on the Gen Out node falls above about 2 MHz (stage 130: −0.66 dB at 2 MHz,
  −8.3 dB at 10 MHz, −18.8 dB at 25 MHz; 25 MHz 0.03 V with 6 inputs on the node, G-07).

## Users

* `hantek6254.acquisition` (`systems/acquisition.md`) decodes frames and simulates this
  interface.

## Depends on

* `hantek6254.usb.Transport` (`systems/usb-transport.md`).
* Protocol: `.llm/references/hantek6254bd-mac.md` §40 to §53, §60;
  `.llm/references/hantek-sdk.md` (amplitude table, cmd `0x1E`, §60 generator).
