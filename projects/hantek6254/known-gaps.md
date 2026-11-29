# hantek6254 — known gaps

**Role:** open defects and missing work. Move a closed item to `known-gaps-closed.md`.
**Cap:** 40 KB.
**Updated:** 2026-11-28 (stage 105)

| ID | Gap | Impact | Found on | Planned stage |
|---|---|---|---|---|
| G-06 | After the amplitude table (stage 105): amplitude at 500 MSa/s and 1 GSa/s is −0.2 to +2.6 % from the 25 MSa/s value (was −7.7 %). Core mismatch: at 500 MSa/s odd samples are 1.8 codes (1.8 %) lower than even; at 1 GSa/s one core is 1.4 codes high. Fix needs a gain per data stream from a known signal (cmd `0x1E` works per stream). | Readings at 500 MSa/s and 1 GSa/s up to 2.6 % high, a small sample-to-sample ripple. | 2026-11-28 | backlog 106 |
| G-08 | Zero trim at 2–10 mV/div: the open input moves by ±2–4 codes (±0.2–0.3 mV) between rates and runs. The trim cannot hold it closer. CH1 and CH2 of this scope are not trimmed yet (the user runs `hantek6254 --zero-cal` with the inputs open). | Small offset at the smallest ranges. | 2026-11-28 | none |
| G-07 | Not verified: bandwidth (no signal generator; the compensation edge is 460 ns), the gain of CH3 and CH4 (no probe), AC coupling. | Readings of fast signals and of CH3, CH4 can be wrong. | 2026-11-28 | none |
