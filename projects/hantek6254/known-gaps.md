# hantek6254 — known gaps

**Role:** open defects and missing work. Move a closed item to `known-gaps-closed.md`.
**Cap:** 40 KB.
**Updated:** 2026-11-28 (stage 107)

| ID | Gap | Impact | Found on | Planned stage |
|---|---|---|---|---|
| G-10 | Not checked after stage 107 with the probes on CH1 and CH2: CH1 and CH2 use the 4-input codes of CH3 and CH4 (the error of an input changes by up to 0.3 % with the channel), and the 1- and 2-input branch codes measured on CH3 and CH4. With CH3 as the trigger source, 3 of 132 trigger cases at ≤ 250 MSa/s are up to 1.07 samples off (limit 1; the old route gives the same). | Up to about 0.2 % on CH2 with CH1 on; none known. | 2026-11-28 | none (user run of `--gain-cal` with probes on CH1, CH2) |
| G-08 | Zero trim at 2–10 mV/div: the open input moves by ±2–4 codes (±0.2–0.3 mV) between rates and runs. The trim cannot hold it closer. With the trim of 2026-11-28: −2.01 to +0.58 code at 2–10 mV/div, all four channels. A few hours later (stage 106): CH1, CH2 +0.5 to +0.9 code at 20 mV/div and +2.6 to +3.7 at 2 mV/div (drift). | Small offset at the smallest ranges. | 2026-11-28 | none |
| G-07 | Not verified: bandwidth (no signal generator; the compensation edge is 460 ns), AC coupling. (The gain of CH3 and CH4 was verified in stage 106.) | Readings of fast signals can be wrong. | 2026-11-28 | none |
