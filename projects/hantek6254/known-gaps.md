# hantek6254 — known gaps

**Role:** open defects and missing work. Move a closed item to `known-gaps-closed.md`.
**Cap:** 40 KB.
**Updated:** 2026-11-29 (stage 120)

| ID | Gap | Impact | Found on | Planned stage |
|---|---|---|---|---|
| G-13 | Hantek channel gain against the FNIRSI meter (stage 130, ±0.5 %): the scope reads 5.3–5.8 % low at 10–100 mV/div, 3.4–3.9 % low at 0.2–1 V/div, 1.5–1.9 % low at 2 V/div (CH1, CH2, CH4). CH3 reads 1.4–1.8 % higher than the others, also with the gain match file. `decode()` uses the nominal 25 codes/div. 5 and 10 V/div not measured (generator ±3.5 V). | Volts and measurements 2–6 % low. | 2026-11-29 | 135 |
| G-12 | Generator against the FNIRSI meter (stage 130): DC and offset 1.0695 × set + 11.3 mV; amplitude 2.7–3.7 % low (factory scale 0.911 applied as the DLL does). Stage 120 saw −5 % and +3.5 % because the Hantek also reads 2–6 % low (G-13): both are causes. | Generator output 3–7 % from the set value. | 2026-11-28 | 135 |
| G-11 | With CH3 as the trigger source, 3 of 132 trigger cases at ≤ 250 MSa/s are +1.04 to +1.07 samples off (limit 1, rising edge). The upstream route gives the same. With CH1 as the source all PASS. | Trigger point up to 0.07 sample past the limit. | 2026-11-28 | none |
| G-08 | Zero trim at 2–10 mV/div: the open input moves by ±2–4 codes (±0.2–0.3 mV) between rates and runs. The trim cannot hold it closer. With the trim of 2026-11-28: −2.01 to +0.58 code at 2–10 mV/div, all four channels. A few hours later (stage 106): CH1, CH2 +0.5 to +0.9 code at 20 mV/div and +2.6 to +3.7 at 2 mV/div (drift). | Small offset at the smallest ranges. | 2026-11-28 | none |
| G-07 | Not verified: AC coupling, and the Hantek input bandwidth (no fast reference source). Stage 130: on the generator node (6 inputs) the Hantek and the FNIRSI see the same fall (5 MHz −3.5 / −3.1 dB, 10 MHz −8.3 / −7.1 dB), so the fall seen in stage 120 is the generator and cable load, not the Hantek input. (The gain of CH3 and CH4 was verified in stage 106.) | Readings of fast signals can be wrong. | 2026-11-28 | none |
