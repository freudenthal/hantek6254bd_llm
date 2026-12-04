# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-12-04

## Current state

* **Active stage:** none.
* **Last action:** 2026-12-04: stage 250 complete. The FPGA clamps after the cmd `0x1E`
  multiply; below gain 1024 a saturated input gives scaled limit codes (forced 1000: 3/252).
  `Frame.clip_codes` from the sent gains, used by `decode()` and records (key `clip_codes`
  only when not (0, 255)); decision §190; G-19 closed; new instrument `clipcheck`. Stage 230
  before: test infrastructure.
* **Next action:** No stage is written. Backlog priority: 300, 320, 390 (*bench*), 260
  (*bench*), 270. A backlog review writes the next stages. The user starts each stage.
* **Bench:** Hantek CH1 and CH2 on Gen Out (stage 250). The user can put CH1 back on the
  probe compensation output.
* **Verification** (one line per check):
  * `uv run pytest -q` in `hantek6254\`: 455 passed in 11.46 s (stage 250, 2026-12-04).
  * I-03: enforced by `tests/conftest.py`; I-01 grep: no match (stage 250, 2026-12-04).
  * `guishot`: PASS, 28.5 frames/s (stage 230, 2026-12-03).
  * `clipcheck --two --record` PASS (A and B); `--force 1000`, `--force 960` PASS
    (stage 250, 2026-12-04).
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
| stage-220-records-refresh-2 | Records refresh II | COMPLETE | 2026-12-03 |
| stage-230-test-infrastructure | Test infrastructure | COMPLETE | 2026-12-03 |
| stage-250-clip-flag-stream-gain | Clip flag at a stream gain that is not 1024 | COMPLETE | 2026-12-04 |

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
uv run hantek6254
uv run hantek6254 --simulated
```
