# hantek6254 — known gaps

**Role:** open defects and missing work. Move a closed item to `known-gaps-closed.md`.
**Cap:** 40 KB.
**Updated:** 2026-11-28 (stage 120)

| ID | Gap | Impact | Found on | Planned stage |
|---|---|---|---|---|
| G-12 | Generator amplitude 3–8 % low (0.952 × set − 3 mV) and offset about 3.5 % high, with the factory scale 0.911 (EEPROM `0x15E0`) applied as the vendor DLL does. Without the scale the amplitude would be about 4 % high. Not known if the generator or the scope gain (±1.5 %, no outside reference) is the cause. | Generator output 5 % from the set value. | 2026-11-28 | none (a loopback trim is possible) |
| G-11 | With CH3 as the trigger source, 3 of 132 trigger cases at ≤ 250 MSa/s are +1.04 to +1.07 samples off (limit 1, rising edge). The upstream route gives the same. With CH1 as the source all PASS. | Trigger point up to 0.07 sample past the limit. | 2026-11-28 | none |
| G-08 | Zero trim at 2–10 mV/div: the open input moves by ±2–4 codes (±0.2–0.3 mV) between rates and runs. The trim cannot hold it closer. With the trim of 2026-11-28: −2.01 to +0.58 code at 2–10 mV/div, all four channels. A few hours later (stage 106): CH1, CH2 +0.5 to +0.9 code at 20 mV/div and +2.6 to +3.7 at 2 mV/div (drift). | Small offset at the smallest ranges. | 2026-11-28 | none |
| G-07 | Not verified: bandwidth (the compensation edge is 460 ns; stage 120: with the generator on CH1 the amplitude falls from about 2 MHz, −13 dB at 25 MHz, but the cable, probe, or generator can be the cause), AC coupling. (The gain of CH3 and CH4 was verified in stage 106.) | Readings of fast signals can be wrong. | 2026-11-28 | none |
