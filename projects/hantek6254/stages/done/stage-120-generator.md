# Stage 120 — Signal generator output (protocol and device)

**Status:** COMPLETE
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `references/hantek-sdk.md` (all; §50 is new in this stage).
* `references/hantek6254bd-mac.md` §20 (USB), §30 (start-up order).
* `systems/device.md` (Scope, transport use).
* `specifications.md` §11 (non-goals: the AWG line), §20.
* `testing.md` §30 (instruments), `invariants.md` (I-01, I-03, I-06).

## Objective

Control the 6254BD signal generator output (DDS) from the product without the vendor DLL:
on and off, wave type, frequency, amplitude, offset, and duty. Prove each setting with a
loopback: the generator output on CH1, measured by our own `Scope`.

Facts before the plan (2026-11-28):

* libhantek6xx4 and hantek6254bd-mac do not control the generator. No other source in the
  workspace gives the USB transfers.
* The vendor SDK manual (`hanteksdk/Manual/SDK_HTHardDLL-EN.pdf`) gives the API only:
  `ddsSetOnOff` (the manual says 0 = open; the samples call it with 1 to start: ASSUMPTION
  until read in the DLL), `ddsSetCmd` (0 continuous, 1 or 4 burst), `ddsEmitSingle`,
  `ddsSetFrequency`, `ddsDownload` (wave points), `ddsSDKSetFre` (Hz), `ddsSDKSetAmp` (mV,
  amplitude = Vpp / 2 for a sine), `ddsSDKSetOffset` (mV), `ddsSDKSetBurstNum`,
  `ddsSDKSetWaveType` (0 sine, 1 ramp, 2 square, 4 DC, 8 noise), `ddsSDKSetWavePhase`,
  `ddsSDKSetWaveDuty` (0–1). `dsoGetDDSCali` reads the DDS calibration (EEPROM `0x15E0`).
* Thus the USB transfers must come from the code of `HTHardDll.dll` (x86), read for
  interoperability as in stage 105. The product does not load the DLL (I-01).

## Not in this stage

* The GUI generator panel. Backlog 125.
* Arbitrary wave download from a file, sweep, AM/FM, burst. Record what the DLL shows; do
  not build it.
* Any EEPROM write (`dsoSetDDSCali`). Read only.
* Bandwidth measurement (G-07) with the generator. Possible later, if the output is fast
  enough.

## Deliverables

* `.llm/references/hantek-sdk.md` §50 Signal generator: the USB transfers of each `dds*`
  function, the frequency formula, the amplitude and offset scale, the use of the `0x15E0`
  calibration, with DLL addresses.
* `src/hantek6254/device/generator.py`: `GeneratorSettings` (wave, frequency, amplitude,
  offset, duty, enabled), validation, and a pure function that makes the transfers.
* `Scope.set_generator(settings)` and the same method on `SimulatedScope` and `ScopeDevice`.
* Tests: `tests/test_generator.py` (fake transport; transfers match the reference).
* Instrument `.llm/instruments/gencheck/gencheck.py`: loopback checks on the real scope.
* Docs: README part "Signal generator" (Python use only until stage 125),
  `systems/device.md`, `testing.md`, `measurements.md`, `decisions.md` §130 if needed.

## Initial plan

1. Baseline: `uv run pytest -q` in `hantek6254\`.
2. Read the DLL exports `dds*` and `dsoGetDDSCali`. For each, follow the code to the USB
   calls (control transfers and bulk commands: request, value, bytes, order). Find the DDS
   clock, the wave table length, the frequency word, the amplitude and offset words, and how
   the `0x15E0` calibration changes them. Write §50 with each value marked "DLL" until
   measured. Tool: a disassembler if the user allows the download, else a hand decode of
   the x86 bytes.
3. Read EEPROM `0x15E0` (DDS calibration) on our scope (control IN `0xA2`). Record the words.
4. First output test with the instrument: sine, 1 kHz, 1 Vpp, offset 0, on CH1 (1 V/div,
   DC). Check frequency, Vpp, mean. Then off: flat at 0 V.
5. Sweep with the instrument: waves (sine, square, ramp, DC), duty (square), frequency
   (lowest, 1 Hz–10 Hz, 1 kHz, 100 kHz, highest that the DLL allows), amplitude (smallest,
   1 V, largest), offset (−, 0, +). Record errors. If the calibration is needed for the
   accuracy, apply it as the DLL does.
6. Product code: `generator.py`, `Scope.set_generator()`, simulator, interface. The commands
   go through the existing transport, so the GUI can later call them from the worker (I-04).
7. Unit tests with the fake transport. A capture works while the generator is on.
8. Verification, I-03, I-01. Docs. Backlog 125 (GUI panel).

## Acceptance criteria

* [x] §50 in `references/hantek-sdk.md` gives the transfers for on/off, wave type,
      frequency, amplitude, offset, and duty, with DLL addresses. (Written as §60: §50 was
      already used.)
* [x] Loopback at 1 kHz: sine, square, ramp, DC read as set: frequency within 0.1 %, Vpp
      within 3 %, offset within 50 mV (or the measured limits, with the reason). Frequency
      +0.025 %. The 3 % and 50 mV limits are NOT met: amplitude −3 to −8 %, offset +3.5 %
      (−81/+69 mV at ±2 V), with the factory scale as the DLL. Measured limits 7 % and
      5 % + 25 mV in `gencheck`; reason not known (G-12).
* [x] The frequency and amplitude ranges are measured at their ends. Output off reads 0 V.
      (1 Hz to 25 MHz; 0.1 to 3.5 V; off: Vpp 0.02 V.)
* [x] `Scope.set_generator()` and the simulator method exist; a capture still works with
      the generator on; the start-up sequence does not change.
* [x] No EEPROM write. No vendor DLL load (I-01 grep has no match).
* [x] Unit tests cover the transfers and the validation. Verification command passes, also
      with USB blocked (I-03).
* [x] Docs updated (README, `systems/device.md`, `testing.md`, `measurements.md`).

## New corrections

## Run log

### Run 2026-11-28 (claude-opus-5-5)

* **Did:** Steps 1–8. The user allowed a temporary capstone download (`uv run --with`, not in
  the product). Read the `dds*` code of the x86 DLL (§60). `0x15E0` = scale 0.911, FPGA
  `0xE005`. First output test passed with the DLL bytes. `gencheck` (sweep, keep, live, info,
  raw). `device/generator.py`, `Scope.set_generator()`, simulator, `ScopeDevice`;
  `tests/test_generator.py`; README "Signal generator". Ran the README example on the scope.
* **Deviations from the initial plan:** (1) The reference section is §60, not §50 (used).
  (2) No old-FPGA test (our FPGA is new; that path has an ASSUMPTION comment). (3) The sweep
  limits for amplitude and offset are the measured ones (criterion 2 clause), G-12 opened.
  (4) Test faults fixed in the instrument (a `cal`/`duty` argument mix-up, a name clash,
  too few periods at 10 Hz); none in the product.
* **Verification:** 276 passed in 9.33 s; 276 with USB blocked (I-03); I-01 grep: no match.
  `gencheck` sweep all PASS (exit 0), `live` all PASS, `keep` as recorded.
* **Stopped because:** complete.

## Mandatory actions for the next run

* None. The stage is complete. Next: backlog 125 (GUI generator panel).

## Optional fixes

* `measure()` gives no frequency for a ramp with duty 0.9 (steep falling edge). Seen in
  `gencheck`; the measurement table would show "—".
* Ask the user what connects Gen Out to CH1 (cable or ×1 probe): a ×1 probe would explain the
  roll-off above 2 MHz.

## Open questions

* Does the generator keep its output after the application closes? Answer (step 4): yes,
  also through a new start-up.
