# hantek6254 — system: device

**Updated:** 2026-11-28 (stage 060)
**Cap:** 40 KB.

## Files

* `hantek6254/src/hantek6254/device/timing.py` — `CLOCK`, `MEMORY`, `DEPTHS`, `RANGES`, `GAINS`,
  window constants, `lane_count()`, `depths_for()`, `divider_rate()`, `sampling_clock()`,
  `max_rate()`, `capture_window()`. Pure functions.
* `hantek6254/src/hantek6254/device/scope.py` — dataclasses `Settings`, `Trigger`, `Frame`;
  errors `SettingsError`, `CaptureError`; helpers `relay_bits()`, `adc_mux()`,
  `gain_register()`, `start_address()`, `trigger_index()`; class
  `Scope`.
* `hantek6254/src/hantek6254/device/calibration.py` — `Calibration`, `CalibrationError`,
  `block_start()` (stage 060).
* `hantek6254/src/hantek6254/device/__init__.py` — exports.
* `hantek6254/tests/test_timing.py`, `hantek6254/tests/test_scope.py`,
  `hantek6254/tests/test_calibration.py` — unit tests.
* `.llm/instruments/capturecheck/capturecheck.py` — hardware check.

## Responsibility

Set the scope front end, ADC routing, sample rate, depth, and edge trigger. Arm, poll, and read
one raw frame of uint8 codes per channel. Port of hantek6254bd-mac `bench_driver.py`
(references/hantek6254bd-mac.md §40 to §53). It does not convert codes to volts and does not
apply a probe factor (stage 060). Position control: only the calibration midpoint.

## Inputs and outputs

* `Scope(transport=None, sleep=time.sleep, clock=time.monotonic)`. Default transport:
  `Transport()`. Context manager.
* `open()`: `Transport.open()`, `read_calibration()`, `Calibration.from_bytes()` (a bad
  signature or size gives `CaptureError`), `initialize_frontend()` (references §46). Time on
  the scope: about 0.3–0.4 s. `scope.calibration` is the `Calibration` object.
* `Calibration.from_bytes(data)` (1154 bytes, word 576 = `0xFBCF`, else `CalibrationError`),
  `uniform(midpoint)`, `to_bytes()`, `midpoint(channel, volts_per_div, adc_inputs)` (references
  §60), `missing()` (used words that are `0xFFFF`; the scope's table has none).
* `Settings(ranges, coupling, rate, depth, channels)`. `ranges` are volts per division from
  `RANGES` (2 mV to 10 V). `coupling` is `"DC"` or `"AC"`. `channels` is a sorted tuple of
  0-based inputs. `depth` must be in `depths_for(lane_count(channels))`.
* `validate(settings)` raises `SettingsError` for a bad setting. `apply(settings)` sends only
  the changed parts and returns the actual sample rate. A second call with the same settings
  sends nothing.
* `Trigger(source, falling, level, auto)`. `level` is an ADC code (128 = centre, 25 codes per
  division). `auto=True` gives a frame without a trigger event.
* `arm(trigger)` starts a capture. `poll()` returns `None` if the capture is not done, else a
  `Frame`. In normal mode, done without a trigger raises `CaptureError`.
* `capture(trigger, timeout=3.0, interval=0.006)`: arm, then poll until a frame or a timeout
  (`CaptureError`).
* `read_frozen(address)` reads the frozen record again from a start address. It gives the same
  bytes as the frame (stage 050 hardware check).
* `Frame(data, channels, rate, depth, triggered, trigger_index, start_address, settings)`.
  `data` holds one `bytes` object per enabled channel. `trigger_index` is the sample index of
  the trigger point (142 ns pipeline delay, ASSUMPTION from upstream).

## Behaviour on the scope (stage 050)

* Stage 090: in a full-memory record (depth × lanes = 65536) the scope writes 8 bytes after the
  reported end address. These overwrite the oldest bytes. `start_address()` starts such a record
  at `end_addr + FULL_MEMORY_OVERRUN` (8). Before the fix, the first 8 bytes were the newest
  data (a false edge, frequency 8–10 % high). Measured with 1 and 4 lanes at 3.2–125 MSa/s.
  hantek6254bd-mac does not do this.
* Stage 090: trigger index minus edge crossing (code 153): within ±0.6 samples at 1.6–12.5
  MSa/s (all depths, full memory included); at 31–250 MSa/s errors of up to one sample group
  (4 or 8 samples) at every depth. Stage 100 checks the 142 ns delay and the phase byte.

* The first frame after `open()` can hold a transient (wrong levels for part of the record).
  Later frames, and frames after a range change, are clean. The upstream delays are the same.
* At 2 V/div the trace has an offset of about +3 codes. At 2 mV/div an open input sits about
  1 division above centre: the calibration has only one block for all ranges ≤ 0.1 V/div.

## Users

* `hantek6254.acquisition` (`systems/acquisition.md`) decodes frames and simulates this
  interface.

## Depends on

* `hantek6254.usb.Transport` (`systems/usb-transport.md`).
* Protocol: `.llm/references/hantek6254bd-mac.md` §40 to §53, §60.
