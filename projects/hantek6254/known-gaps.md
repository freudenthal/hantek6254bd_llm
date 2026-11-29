# hantek6254 — known gaps

**Role:** open defects and missing work. Move a closed item to `known-gaps-closed.md`.
**Cap:** 40 KB.
**Updated:** 2026-11-28 (stage 100)

| ID | Gap | Impact | Found on | Planned stage |
|---|---|---|---|---|
| G-05 | Zero level error: an input offset of 2.2–2.9 mV at 20 mV/div and below (36 codes at 2 mV/div), and up to 3 codes at 0.2 and 2 V/div. The calibration table has one block for all ranges ≤ 0.1 V/div. | Small signals read too high. | 2026-11-28 | backlog 105 |
| G-06 | Amplitude at 1 GSa/s is 6.1 % low. At 500 MSa/s odd samples are 1–2 % lower than even samples. Up to 250 MSa/s no error. | Voltage readings at 500 MSa/s and 1 GSa/s are low. | 2026-11-28 | backlog 105 |
| G-07 | Not verified: bandwidth (no signal generator; the compensation edge is 460 ns), the gain of CH3 and CH4 (no probe), AC coupling. | Readings of fast signals and of CH3, CH4 can be wrong. | 2026-11-28 | none |
