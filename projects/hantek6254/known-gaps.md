# hantek6254 — known gaps

**Role:** open defects and missing work. Move a closed item to `known-gaps-closed.md`.
**Cap:** 40 KB.
**Updated:** 2026-11-28 (stage 106)

| ID | Gap | Impact | Found on | Planned stage |
|---|---|---|---|---|
| G-09 | 4 ADC inputs (up to 250 MSa/s) with 2 or more channels: a channel on ADC input 2 reads +0.6 to +0.8 % against input 1 (CH2 measured; inputs 3, 4 not measured). At 250 MSa/s odd and even samples differ by 0.4–0.5 code. With the gain match, CH4 alone at 500 MSa/s keeps a core spread of 0.59 code (shared branch codes; two branch codes at their limit). | Up to 0.8 % on the second and later channels at low rates; a small ripple. | 2026-11-28 | backlog 107 |
| G-08 | Zero trim at 2–10 mV/div: the open input moves by ±2–4 codes (±0.2–0.3 mV) between rates and runs. The trim cannot hold it closer. With the trim of 2026-11-28: −2.01 to +0.58 code at 2–10 mV/div, all four channels. A few hours later (stage 106): CH1, CH2 +0.5 to +0.9 code at 20 mV/div and +2.6 to +3.7 at 2 mV/div (drift). | Small offset at the smallest ranges. | 2026-11-28 | none |
| G-07 | Not verified: bandwidth (no signal generator; the compensation edge is 460 ns), AC coupling. (The gain of CH3 and CH4 was verified in stage 106.) | Readings of fast signals can be wrong. | 2026-11-28 | none |
