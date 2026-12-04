# hantek6254 — system: analysis

**Updated:** 2026-12-04 (stage 250)
**Cap:** 40 KB.

## Files

* `hantek6254/src/hantek6254/analysis/measure.py` — `Measurement`, `measure()`, `frequency()`,
  `rising_crossings()`, `HYSTERESIS`.
* `hantek6254/src/hantek6254/analysis/records.py` — `Record`, `RecordError`, `EXTENSION`,
  `MAX_FILE_SIZE`, `RECORD_PROBES`.
* `hantek6254/src/hantek6254/analysis/__init__.py` — exports.
* `hantek6254/tests/test_measure.py`, `hantek6254/tests/test_records.py`.

## Responsibility

Measure one channel of a record. Save and load record files (`.hk6254`) in the format of
hantek6254bd-mac `waveform.py` (references §54). Write CSV. No Qt, no USB.

## Inputs and outputs

* `measure(volts, rate, resolution=0.0, clipped=False) -> Measurement`: `maximum`, `minimum`,
  `mean`, `rms`, `frequency` (Hz or None), `clipped`; properties `peak_to_peak`, `period`. All
  samples of the record. Mean and RMS are not cycle values.
* `frequency()`: rising crossings of the mid level `(max + min) / 2`. A crossing counts only
  after the signal was below `mid − 10 % Vpp` and goes above `mid + 10 % Vpp`. Crossing time by
  linear interpolation. Frequency = (crossings − 1) × rate / (last − first). None if fewer than
  2 crossings or Vpp ≤ `resolution` (the GUI gives 2 ADC codes). numpy only, no Python loop
  over samples.
* `Record(raw, rate, scales, probes, couplings, source, slope, level, trigger_index, time_div,
  channels, average=None, averages=1, gains=(1, 1, 1, 1), clip_codes=((0, 255),) * 4)`. `gains` is the volts factor of each
  channel (stage 135, from `Frame.gains`); `waveform()` and `write_csv()` use it. `scales` are V/div at the BNC. `level` is volts at the
  probe tip (upstream `scope.py`: threshold `128 + 25 × level / (scale × probe)`). `channels`
  and `source` are 0-based; the file has 1-based `channels` and a 0-based `source`.
* `Record.from_frame(frame, probes, trigger, level, time_div)`. If the trigger source is not in
  the frame, the first channel is the source.
* `Record.waveform()` → `Waveform` (averaged codes if the file has them). "Clipped" from
  the raw codes and `clip_codes` (stage 250). `Record.settings` →
  `Settings`.
* `save(path)`: compact JSON, `allow_nan=False`, temporary file in the same folder, then
  `os.replace`. Keys: the upstream keys, and `gains` (4 factors, rounded to 6 decimals) only
  when a factor is not 1. A record of a scope with no volts correction has no `gains` key.
  `clip_codes` (4 [low, high] pairs, stage 250) only when a pair is not [0, 255].
  ASSUMPTION: hantek6254bd-mac refuses a file with `gains` (its `Waveform(**data)`
  refuses unknown keys); not tested (backlog 360). `version` 1 if the channels are 1..n and n ≠ 3, else 2. Probes are written as int if whole.
* `load(path)`: limit 8 MB; all upstream checks (version, channels, base64, depth in `DEPTHS`,
  memory, rate 0–1 GHz, time/div 0–1000 s, finite level, source, slope, trigger index, 4
  scales/probes/couplings, values in `RANGES`, probes 1/10/100, AC/DC, averages 1–64 with
  `average` codes 0–255). `gains` is optional: a list of 4 numbers in `VOLTS_FACTOR_LIMIT`
  (0.85–1.2); no `gains` gives factors 1. `clip_codes` is optional: 4 pairs of int with
  0 ≤ low < 128 < high ≤ 255; no key gives (0, 255). Other unknown keys are refused. Errors: `RecordError` with the file name.
* `write_csv(path)`: header `time_s`, `CHn_V` (or `CHn_avg_V`), `CHn_code`; one row for each
  sample; time 0 = trigger index, or depth / 2.

## Notes

* The upstream sample `SAMPLE-CH1-CH2.hk6254` header: rate 801282.05, scales 0.1/0.2/0.5/0.5,
  probes 1, DC, source 0, Rising, level 0.11, trigger index 2050, time/div 0.0002, version 1,
  channels 1–4, depth 4096. `test_records.py` uses these values. Stage 100: the file is in
  `.llm/references/hantek6254bd-mac/` (not in the product). `Record.load()` loads it, and
  `save()` writes the same bytes.
* A record saved by this application: 22094 bytes at 4 channels × 4096.

## Depends on

* `hantek6254.acquisition.decode` (`Waveform`, `codes_to_volts`, `CENTER`, `CODES_PER_DIV`).
* `hantek6254.device` (`Frame`, `Settings`, `Trigger`, `DEPTHS`, `MEMORY`, `RANGES`,
  `VOLTS_FACTOR_LIMIT`).
