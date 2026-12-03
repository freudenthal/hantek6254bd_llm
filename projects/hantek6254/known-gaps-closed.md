# hantek6254 — closed known gaps

**Role:** gaps that are closed. Append only.
**Cap:** 40 KB.
**Updated:** 2026-12-03

| ID | Gap | Closed on | Closed by | How |
|---|---|---|---|---|
| G-04 | The product has no license file. | 2026-11-28 | stage-010 | MIT `LICENSE` added. See `decisions.md` §50. |
| G-13 | Hantek channel gain 1.5–5.8 % low against the FNIRSI meter; CH3 1.6 % high against the others. | 2026-11-29 | stage-135 | Per-unit volts factor for each channel and range (`volts-cal.json`, decision §160). Run 4: 0.01–10 V/div within ±0.5 %, 1, 2, 4 channels. What stays: G-14, G-15. |
| G-01 | The scope is bound to the Hantek service `Oscilloscope`. HVCI blocks that driver. | 2026-11-28 | stage-030 | Zadig 2.9 bound WinUSB. `usbprobe` PASS before and after a replug. |
| G-02 | The Hantek packages `oem213.inf` and `oem219.inf` stay in the driver store and can bind again. | 2026-11-28 | stage-030 | The user removed both with `pnputil /delete-driver /uninstall`. WinUSB stays bound. `usbprobe` PASS. |
| G-03 | The upstream protocol was tested on one 6254BD on macOS only. Gain, bandwidth, and interleave accuracy are not verified. | 2026-11-28 | stage-100 | `accuracy` sweeps: gain of CH1 and CH2 correct at 0.5–10 V/div; time base within 0.0004 %; trigger index fixed. What is still wrong or not verified is in G-05, G-06, G-07. |
| G-05 | Zero level error: input offset 2.2–2.9 mV at ≤ 20 mV/div, up to 3 codes at 0.2 and 2 V/div. | 2026-11-28 | stage-105 | Zero trim with the offset DAC (`hantek6254 --zero-cal`, `decisions.md` §80). CH3, CH4: ≤ 0.27 code at ≥ 20 mV/div, all rates. Remainder at 2–10 mV/div in G-08. |
| G-06 | Amplitude at 500 MSa/s and 1 GSa/s (−7.7 %, then −0.2 to +2.6 % with the table ratio) and core mismatch (1.8 codes). | 2026-11-28 | stage-106 | Gain match (`hantek6254 --gain-cal`, `decisions.md` §90): amplitude within 0.5 % of 25 MSa/s, core spread 0.1–0.5 code on CH1–CH4. The rest (CH4 0.59 code, input 2 at low rates) is in G-09. |
| G-09 | 4 ADC inputs: a channel on input 2 read +0.6 to +0.8 % against input 1; odd/even 0.4–0.5 code at 250 MSa/s; CH4 core spread 0.59 at 500 MSa/s. | 2026-11-28 | stage-107 | Fine gain codes by channel and ADC input (`decisions.md` §100); ADC power-down in the route (one 2-input state); unused channel in lane 4. CH3, CH4 on inputs 1–4: −0.17 to +0.06 %, core spread ≤ 0.16 code; 500 MSa/s spread ≤ 0.21. CH1, CH2 not checked: G-10. |
| G-10 | CH1 and CH2 not checked after the stage 107 changes (they used the CH3, CH4 codes). | 2026-11-28 | stage-107 | `--gain-cal` with probes on CH1, CH2, then `accuracy inputs interleave amplitude gain trigger --signal 1,2`: all PASS (inputs −0.02 to +0.04 %, spreads ≤ 0.28 code, trigger ≤ 1 sample). The CH3 trigger tail is in G-11. |
| G-12 | Generator 3–7 % from the set value (DC and offset 1.0695 × set + 11.3 mV, amplitude 2.7–3.7 % low, frequency +244 ppm). | 2026-12-03 | stage-140 | Generator trim in `volts-cal.json` (decision §170). `gentrim` 6 of 6: meter DC −1.0 to +2.0 mV, slow square −0.29 to −0.51 %, Hantek square 100 Hz +0.97 to +1.30 %, offset ±3 V −0.64 / −0.74 %, frequency −0.4 / +0.6 ppm. The amplitude at 0.05 Hz is about 1.5 % below 100 Hz: the trim takes the mean. |
| G-16 | `scope.py` used `FULL_SCALE_STEP` in `_match_fullscale()` with no import: the fallback slope of the gain calibration raised `NameError` (since stage 106). | 2026-12-03 | stage-150 | Import added, `_match_fullscale()` annotated `-> float`. `test_match_fullscale_falls_back_to_the_nominal_slope`: equal amplitudes give `per_code == FULL_SCALE_STEP` and a code within `FULL_SCALE_LIMIT`. |
