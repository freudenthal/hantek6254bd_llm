# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-12-03

## Current state

* **Active stage:** none.
* **Last action:** 2026-12-03: stage 210 complete. `systems/` device, gui, acquisition,
  analysis and `testing.md` §20 (one row per test file, all counts OK) match the code;
  product `README.md`: clone URL, accuracy with and without `volts-cal.json`, Volts
  correction, generator accuracy, `gains` in records, window settings, damaged file, `Cal:`.
* **Next action:** Stage 220 (written 2026-12-03), then 230, then 250 (*bench*: CH1 on
  Gen Out). Backlog reviewed 2026-12-03. The user starts each stage.
* **Bench:** Hantek CH1 (probe ×1) on the probe compensation output (stage 200).
* **Verification** (one line per check):
  * `uv run pytest -q` in `hantek6254\`: 438 passed in 10.78 s (stage 210, 2026-12-03).
  * I-03 (no device): 438 passed; I-01 grep: no match (stage 210, 2026-12-03).
  * `guishot`: PASS (stage 180, 2026-12-03).
  * `guilive` 12 of 12, `--replug` PASS (stage 200, 2026-12-03).
  * `gencheck sweep` all PASS but 25 MHz (G-07), `live`, `keep` (stage 200, 2026-12-03).
  * `genpanel` 9 of 9 (stage 200, 2026-12-03).
  * `capturecheck --signal`, `--ac` PASS (stage 200, 2026-12-03).
  * `crosscheck gentrim` 6 of 6 (stage 140, 2026-12-03).
  * `crosscheck gaincheck --small` (stage 145, 2026-12-03).
  * `crosscheck gaincheck` 0.01–10 V/div within ±0.5 % (stage 135, 2026-11-29).
  * `crosscheck` meter reference (stage 130, 2026-11-29).
  * `accuracy` (stage 107, 2026-11-28; G-11).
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
| stage-210-records-readme-refresh | Records and README refresh | COMPLETE | 2026-12-03 |
| stage-220-records-refresh-2 | Records refresh II | NOT STARTED | 2026-12-03 |
| stage-230-test-infrastructure | Test infrastructure | NOT STARTED | 2026-12-03 |
| stage-250-clip-flag-stream-gain | Clip flag at a stream gain that is not 1024 | NOT STARTED | 2026-12-03 |

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
uv run hantek6254
uv run hantek6254 --simulated
```
