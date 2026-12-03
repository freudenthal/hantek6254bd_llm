# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-12-03

## Current state

* **Active stage:** none.
* **Last action:** 2026-12-03: stage 200 complete. `gencheck` and `genpanel` on
  `scope_factory()` with final limits (amplitude 2 %, offset 2 % + 35 mV; panel ±3 %, ±1.5 %);
  AC coupling verified (G-07 AC half closed); the first frame after open read 10–16 % high,
  so the worker drops it (G-18 closed); G-22 not reproduced; `guilive --replug` PASS twice.
  Before: 190 (`scope.py` split), 180 (window state), 170 (error box, cal label), 160
  (no retry on a damaged file), 150 (calibration file safety), 145, 140, 138, 135.
* **Next action:** Stage 210 (written 2026-11-29). The user starts each stage.
* **Bench:** Hantek CH1 (probe ×1) on the probe compensation output (stage 200).
* **Verification:** 2026-12-03 (stage 200), `uv run pytest -q` in `hantek6254\`: 438 passed
  in 10.85 s. `guishot` PASS (stage 180).
  Hardware (stage 200): `gencheck sweep` all PASS but 25 MHz on the node (G-07), `live`,
  `keep`; `genpanel` 9 of 9; `capturecheck --signal`, `--ac` PASS; `guilive` 12 of 12,
  `--replug` PASS. Earlier: `gentrim` 6 of 6 (140); `gaincheck --small` (145);
  `gaincheck` 0.01–10 V/div (135); `crosscheck` (130); `accuracy` (107, G-11).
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
| stage-138-bench-data-out-of-scratch | Bench data out of scratch | COMPLETE | 2026-11-29 |
| stage-140-generator-trim | Generator trim | COMPLETE | 2026-12-03 |
| stage-145-ch3-probe-swap-small-ranges | CH3 probe swap and the smallest ranges | COMPLETE | 2026-12-03 |
| stage-150-calibration-files-device-hardening | Calibration file safety and device hardening | COMPLETE | 2026-12-03 |
| stage-160-calibration-file-error-no-retry | A damaged calibration file stops the retry loop | COMPLETE | 2026-12-03 |
| stage-170-gui-error-reporting-status | GUI error reporting and calibration status | COMPLETE | 2026-12-03 |
| stage-180-window-state-persistence | Save and restore the window state | COMPLETE | 2026-12-03 |
| stage-190-split-scope-module | Split scope.py by concern | COMPLETE | 2026-12-03 |
| stage-200-generator-instruments-ac-first-frame | Generator instruments on the application scope, AC coupling, first frame | COMPLETE | 2026-12-03 |
| stage-210-records-readme-refresh | Records and README refresh | NOT STARTED | 2026-11-29 |

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
uv run hantek6254
uv run hantek6254 --simulated
```
