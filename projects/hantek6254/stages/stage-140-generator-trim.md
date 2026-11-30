# Stage 140 — Generator trim

**Status:** NOT STARTED
**Updated:** 2026-11-29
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

* [ ] `GeneratorTrim` saves, loads, and checks its limits; a file without `generator` loads
      with no trim (tests).
* [ ] `set_generator()` with a trim sends the trimmed offset, DC, amplitude, and frequency
      words; `Scope.generator` keeps the set values; with no trim the bytes are the same as
      before (tests).
* [ ] With a trim, a set amplitude of 3.5 V gives a word ≤ 2048 and no error (test).
* [ ] Verification passes: pytest count and time, I-03, I-01.
* [ ] `gentrim`, meter: DC from −1.8 to +2.6 V within ±(0.5 % + 2 mV); square amplitude
      0.5–1.5 V within ±1 %.
* [ ] `gentrim`, Hantek CH1 (volts correction, FNIRSI in scope mode): amplitude 0.5–3.5 V
      within ±1.5 % and not clipped at 3.5 V; offset ±3.0 V within ±1.5 %; frequency 1 and
      10 kHz within ±20 ppm of the Hantek clock.
* [ ] `genpanel` and `gencheck sweep` all PASS (limit changes recorded).
* [ ] Records updated; G-12 closed, or what stays is written in it.

## New corrections

## Run log

## Mandatory actions for the next run

* Do steps 1–7. Ask the user step 6 before any USB call to the FNIRSI unit. Hantek CH1 is
  on the compensation output after stage 135: the user must move it back to Gen Out.
* Stage 138 runs first. It moves the `export` inputs (`dc-fit.csv`, `amp.csv`, `clock.csv`,
  `gaincheck-run*.csv`, `fnirsi-before.json`) to `.llm/instruments/crosscheck/data/`. Read
  them from there (the `DATA` constant of `bench.py`), not from `.llm/scratch/crosscheck/`.
  If stage 138 is not COMPLETE, stop and ask the user. At the close, do not delete an export
  input.
* Step 6: `gencheck` and `genpanel` open a bare `Scope` (C-03). They do not load
  `volts-cal.json`, so they do not test the trim. Their runs here check only that nothing
  else changed. Record a limit change as provisional. Stage 200 runs them on
  `scope_factory()` and sets the final limits.

## Optional fixes

* None. (The move of the `export` inputs out of scratch is stage 138.)

## Open questions

* Does the amplitude error depend on the frequency below 1 MHz (meter at 0.05 Hz,
  Hantek at 100 Hz; stage 130 saw −3.2 % and −1.8 %)? `gentrim` gives both; if they differ
  by more than 1 %, say so here.
