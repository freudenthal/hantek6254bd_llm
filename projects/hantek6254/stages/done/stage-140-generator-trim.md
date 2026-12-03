# Stage 140 — Generator trim

**Status:** COMPLETE (1 criterion not met: see the run log)
**Updated:** 2026-12-03
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `todo.md`, `corrections.md` (C-01 to C-04).
* `known-gaps.md` G-12, G-07.
* `decisions.md` §130 Generator control from the vendor DLL code, §140 Generator panel,
  §150 The FNIRSI meter is the DC reference, §160 Volts correction.
* `measurements/stages-110-on.md`, the stage 130 rows "Hantek generator DC", "Hantek
  generator amplitude", "Clocks".
* `.llm/instruments/crosscheck/handoff.md` §2–§6, and `gain.py` (`export`, `gaincheck`).
* Product: `device/generator.py` (`amplitude_word()`, `offset_word()`, `frequency_word()`,
  `cmd_parameters()`), `device/scope.py` (`set_generator()`), `device/calibration.py`
  (`VoltsCal`).

## Objective

The generator output is 3–7 % from the set value (G-12, stage 130, against the FNIRSI
meter): DC and offset = 1.0695 × set + 11.3 mV; amplitude 2.7–3.7 % low (factory scale
0.911 applied); frequency +244 ppm against the Hantek clock. Add a per-unit generator trim
to `volts-cal.json`, so that the output agrees with the set value: DC within ±(0.5 % + 2 mV)
and amplitude within ±1 % against the meter, frequency within ±20 ppm of the Hantek clock.

## Not in this stage

* The roll-off above 1 MHz (G-07: it is the node, generator and cables). The trim is for low
  frequencies.
* The Hantek CH3 fault (G-14) and the smallest ranges (G-15, backlog 145).
* An absolute frequency reference. The Hantek and FNIRSI clocks agree within about 10 ppm;
  neither is checked against a better clock.
* GUI changes. The panel shows and sends the set values; the trim is in the device layer.
* Any EEPROM write (`dsoSetDDSCali` or other).

## Deliverables

* Product (4 files):
  * `device/calibration.py`: `GeneratorTrim` (`offset_gain`, `offset_zero` in V,
    `amplitude_gain`, `frequency_gain`; each true / set) and `VoltsCal.generator`
    (`GeneratorTrim | None`). Optional key `generator` in `volts-cal.json` (version stays 1).
    Limits: gains 0.85–1.2, frequency gain 0.999–1.001, `|offset_zero|` ≤ 0.1 V; else
    `CalibrationError`.
  * `device/scope.py`: `set_generator()` sends the words of the trimmed values: offset
    (offset − zero) / offset gain (also the "dc" wave), amplitude / amplitude gain,
    frequency / frequency gain. `Scope.generator` keeps the set values (the change check
    and the GUI use them). No trim: the same bytes as before.
  * `device/generator.py`: the module text (measured errors and the trim). The amplitude
    limit: with the trim, a set amplitude of 3.5 V needs 3.62 V before the factory scale.
    The DLL clamps at 3500 mV; the word for 3.62 V at scale 0.911 is 1926 (below 2048).
    Clamp the word at 2048, not the millivolts, when a trim is in use. ASSUMPTION: word 2048
    is the full DAC scale; step 6 checks the output at 3.5 V.
  * `tests/test_volts_cal.py`: trim file, trimmed words, no-trim bytes, limits.
* Instrument `.llm/instruments/crosscheck/gain.py` (or a new `gen.py` if `gain.py` passes
  30 KB):
  * `export` also writes `generator`: offset gain and zero from the `dc-fit.csv` sweep row
    (`hantek-gen`, `sweep`: 1.06954, 0.011306 V); amplitude gain = mean of the meter rows of
    `amp.csv` (meter_amp_v / set_amp_v: 0.9634, 0.9726, 0.9676 → 0.9679); frequency gain =
    1 + mean `hantek_vs_set_ppm` of `clock.csv` (243.6 ppm).
  * `gaincheck` sets its own generator levels from the stage 130 line: it must clear
    `scope.volts_cal.generator` after the load, or the levels move twice.
  * `gentrim`: with the trim loaded. Meter mode: DC at 9 levels from −1.8 to +2.6 V; square
    0.05 Hz, 0.5, 1.0, 1.5 V (plateaus, as `amp`). FNIRSI in scope mode: Hantek CH1 with the
    volts correction, square 100 Hz at 0.5–3.5 V; offset ±3.0 V; sine 1 kHz and 10 kHz,
    frequency against the Hantek clock (as `clock`). Writes `gentrim.csv`.
* Records: `known-gaps.md` (G-12), `measurements.md`, `decisions.md` §170, `testing.md`,
  `handoff.md`, `todo.md`, `readme.md`.

## Initial plan

1. Boot. Baseline `uv run pytest -q` in `hantek6254\`.
2. `GeneratorTrim` and `VoltsCal.generator`, with tests.
3. The trim in `set_generator()` and the amplitude word limit, with tests (fake transport:
   the bytes of `cmd_parameters()` with and without the trim).
4. `uv run pytest -q`; the same with `usb.core.find` finding no device (I-03); the I-01 grep.
5. `export` (generator part), the `gaincheck` fix, `gentrim`. Test `export` offline on a
   temporary `LOCALAPPDATA` first (as stage 135).
6. Ask the user: Hantek CH1 back from the compensation output to the Gen Out node (stage 130
   cabling), no FNIRSI program on the port, the hantek6254 GUI closed. Run `export`,
   `gentrim`, `restore`. Then `genpanel` and `gencheck sweep` (CH1 on Gen Out): if a limit
   now fails because the output is right (the old limits allow for the old errors), change
   the limit and record why.
7. Records. Commit the product, then `.llm`. Do not push.

## Acceptance criteria

* [x] `GeneratorTrim` saves, loads, and checks its limits; a file without `generator` loads
      with no trim (tests).
* [x] `set_generator()` with a trim sends the trimmed offset, DC, amplitude, and frequency
      words; `Scope.generator` keeps the set values; with no trim the bytes are the same as
      before (tests).
* [x] With a trim, a set amplitude of 3.5 V gives a word ≤ 2048 and no error (test).
* [x] Verification passes: pytest count and time, I-03, I-01.
* [x] `gentrim`, meter: DC from −1.8 to +2.6 V within ±(0.5 % + 2 mV); square amplitude
      0.5–1.5 V within ±1 %.
* [x] `gentrim`, Hantek CH1 (volts correction, FNIRSI in scope mode): amplitude 0.5–3.5 V
      within ±1.5 % and not clipped at 3.5 V; offset ±3.0 V within ±1.5 %; frequency 1 and
      10 kHz within ±20 ppm of the Hantek clock.
* [ ] `genpanel` and `gencheck sweep` all PASS (limit changes recorded). NOT MET: see
      the run log (not caused by this stage; G-22, G-07).
* [x] Records updated; G-12 closed, or what stays is written in it.

## New corrections

## Run log

### Run 2026-12-03 (claude-opus-5-5)

* **Did:** steps 1–5. Baseline 322 passed in 8.82 s (stage 145 close). `GeneratorTrim`
  (limits in `__post_init__`), `VoltsCal.generator`, optional `generator` key;
  `cmd_parameters(settings, scale, trim)` and `amplitude_word(..., trimmed)` (word clamp
  `AMPLITUDE_WORD_MAX` 2048 with a trim); `set_generator()` passes `volts_cal.generator`.
  16 new tests: 338 passed in 8.04 s; 338 with `usb.core.find` finding no device (I-03);
  I-01 grep no match. `gain.py`: `generator_trim()` in `export`, `gaincheck` clears the trim,
  `gentrim`; `gain.py` 28 KB. Offline `export` (temporary `LOCALAPPDATA`): same 48 factors and
  device; trim 1.069541, 0.011306 V, 0.96783, 1 + 243.58 ppm: 5 of 5 PASS; the real files did
  not change.
* **Deviations from the initial plan:**
  1. Stage 145 ran first (the user skipped the 140 gate). The bench is the stage 145 cabling:
     Hantek CH1–CH4 on the node, the probes of CH1 and CH3 swapped. Mandatory action "CH1 on
     the compensation output" does not apply.
* **Steps 6–7:** `export` (48 factors and the trim). `gentrim` run 1: 4 of 6 (meter square
  0.5, 1.0 V no plateaus; Hantek square +1.33 to +2.21 %). Run 2 (amplitude gain = mean of
  meter and Hantek, 0.975354): 5 of 6 (meter square 0.5, 1.0 V again a constant +A/2).
  `--meter-square` with a CH1 capture every 0.5 s: all switch. Run 3: Hantek 1.5 V +1.55 %
  (median = whole code). Run 4 (plateau means): 6 of 6 PASS. `genpanel` 7 of 8 (check 6: 6.5,
  7.5 frames/s; 9.5 with the product of stage 135, so not this stage: G-22). `gencheck
  sweep`: all PASS to 10 MHz; 25 MHz 0.031 V on the 6-input node (G-07; not a limit change).
  No limit changed. Each run ended with `restore` PASS. Final `uv run pytest -q`: 338 passed
  in 14.25 s. G-12 closed; G-22, G-23 new. Records: decision §170, 3 measurement rows.
* **More deviations:**
  2. Amplitude gain: the mean of the meter (0.05 Hz) and Hantek (100 Hz) means of `amp.csv`,
     not the meter mean only. The meter value alone left 100 Hz at +1.3 to +2.2 %.
  3. `gentrim`: plateau medians for the meter square (the `plateaus()` means take in edge
     readings), plateau means for the Hantek square (a median is a whole code), a CH1 capture
     every 0.5 s in the slow-square wait (as `amp`), `--meter-square`, `gentrim-meter.csv`.
  4. `crosscheck.py`: `gentrim` in `COMMANDS` (one line; file not in the deliverables).
  5. Acceptance criterion 7 is not met: `genpanel` check 6 frame rate (G-22) and `gencheck`
     25 MHz on the node (G-07). Stage 200 runs both on `scope_factory()` and sets the limits.
* **Left:** none.

## Mandatory actions for the next run

* None. The stage is COMPLETE. Stage 200: `genpanel` check 6 (G-22) and `gencheck` 25 MHz with CH1 alone on Gen Out.

## Optional fixes

* None. (The move of the `export` inputs out of scratch is stage 138.)

## Open questions

* Does the amplitude error depend on the frequency below 1 MHz (meter at 0.05 Hz,
  Hantek at 100 Hz; stage 130 saw −3.2 % and −1.8 %)? `gentrim` gives both; if they differ
  by more than 1 %, say so here.
  **Answer (stage 140):** yes. Meter 0.05 Hz −2.7 to −3.7 %, Hantek 100 Hz −1.3 to −2.4 % (stage 130); with the trim −0.3 to −0.5 % and +1.0 to +1.3 %: about 1.5 %. The trim takes the mean.
