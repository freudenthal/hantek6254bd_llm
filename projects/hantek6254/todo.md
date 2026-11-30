# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-11-29

## Current state

* **Active stage:** stage-130-fnirsi-cross-check (NOT STARTED).
* **Last action:** 2026-11-29: stage 125 complete. Generator row under the measurement
  table (`gui/generator_panel.py`), sent by the worker; panel settings at open, output off
  at close. Before: stage 120 (`Scope.set_generator()`, G-12).
* **Next action:** Start stage 130 (cross check with the FNIRSI 2C53T, its meter as the DC
  reference). Ask the user its step 2 first. Bench: Hantek Gen Out on all Hantek and FNIRSI
  channels and the FNIRSI meter; FNIRSI generator not connected.
* **Verification:** 2026-11-29, `uv run pytest -q` in `hantek6254\`: 301 passed in 8.24 s.
  Hardware: `genpanel` 8 of 8 PASS; `gencheck` all PASS; `guilive` 12 of 12 PASS (stage 115, Run 28.3 frames/s). `accuracy` (stage 107): `--signal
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
| stage-130-fnirsi-cross-check | Cross check with the FNIRSI 2C53T (meter as the DC reference) | NOT STARTED | 2026-11-29 |

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
uv run hantek6254
uv run hantek6254 --simulated
```
