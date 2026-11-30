# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-11-29

## Current state

* **Active stage:** none.
* **Last action:** 2026-11-29: stage 135 complete. Per-unit volts factor for each
  channel and range (`volts-cal.json`, decision §160): 0.01–10 V/div within ±0.5 % of the
  FNIRSI meter. G-13 closed; new G-14 (Hantek CH3 low-range path intermittent) and G-15
  (2, 5 mV/div about ±2 %). Hantek CH1 is on the compensation output now.
  Before: stage 130 complete. `crosscheck` instrument and handoff;
  FNIRSI meter as the DC reference. Hantek reads 1.5–5.8 % low (G-13); generator DC
  1.0695 × set + 11.3 mV, amplitude −3 % (G-12); FNIRSI counts per volt for ranges 0–9;
  G-07 roll-off is the node. Before: stage 125 (generator panel).
* **Next action:** Stage 140 is written, not started: the user starts it. Then backlog 145
  (CH3 probe swap, 2 and 5 mV/div).
* **Verification:** 2026-11-29, `uv run pytest -q` in `hantek6254\`: 322 passed in 8.70 s.
  Hardware: `gaincheck` 0.01–10 V/div PASS, `guilive` 12 of 12 PASS (stage 135);
  `crosscheck` all subcommands PASS (stage 130); `genpanel` 8 of 8 PASS; `gencheck` all PASS; `guilive` 12 of 12 PASS (stage 115, Run 28.3 frames/s). `accuracy` (stage 107): `--signal
  1,2` all PASS; `--signal 3,4` all PASS except 3 marginal trigger cases (G-11).
* **Blocked on:** nothing.
* **Uncommitted work:** none.

## Stage status

| Stage | Title | Status | Updated |
|---|---|---|---|
| stage-010-product-skeleton | Product skeleton | COMPLETE | 2026-11-28 |
| stage-020-protocol-references | Protocol references | COMPLETE | 2026-11-28 |
| stage-030-winusb-bind | Bind WinUSB and probe the scope | COMPLETE | 2026-11-28 |
| stage-040-usb-transport | USB transport | COMPLETE | 2026-11-28 |
| stage-050-device-capture | Device settings and raw capture | COMPLETE | 2026-11-28 |
| stage-060-calibration-simulator | Calibration decode and simulated device | COMPLETE | 2026-11-28 |
| stage-070-gui-shell | GUI shell | COMPLETE | 2026-11-28 |
| stage-080-gui-live | GUI live acquisition | COMPLETE | 2026-11-28 |
| stage-090-measure-export-replay | Measurements, export, and replay | COMPLETE | 2026-11-28 |
| stage-100-hardware-validation | Hardware validation | COMPLETE | 2026-11-28 |
| stage-105-accuracy-corrections | Accuracy corrections | COMPLETE | 2026-11-28 |
| stage-106-gain-match | Gain match per data stream | COMPLETE | 2026-11-28 |
| stage-107-four-input-gain-match | Gain match for 4 ADC inputs | COMPLETE | 2026-11-28 |
| stage-110-launcher | Launcher | COMPLETE | 2026-11-28 |
| stage-115-time-zoom | Zoom and scroll on the time axis | COMPLETE | 2026-11-28 |
| stage-120-generator | Signal generator output (protocol and device) | COMPLETE | 2026-11-28 |
| stage-125-generator-panel | Generator panel in the window | COMPLETE | 2026-11-29 |
| stage-130-fnirsi-cross-check | Cross check with the FNIRSI 2C53T (meter reference) | COMPLETE | 2026-11-29 |
| stage-135-volts-correction | Volts correction per channel and range | COMPLETE | 2026-11-29 |
| stage-140-generator-trim | Generator trim | NOT STARTED | 2026-11-29 |

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
uv run hantek6254
uv run hantek6254 --simulated
```
