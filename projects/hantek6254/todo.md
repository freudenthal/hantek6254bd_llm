# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-12-03

## Current state

* **Active stage:** none.
* **Last action:** 2026-12-03: stage 180 complete. The real scope window saves and
  restores its setup in `window-state.json` (§180); generator output off at start.
  Before: 2026-12-03: stage 170 complete. One error box at a time (Stop
  first), both entries log and set the hook, device events logged with repeats
  collapsed, elided message label, `Cal: zero gain volts` in the status bar.
  Before: 2026-12-03: stage 160 complete. A damaged calibration file gives
  `CalibrationFileError` at open; the GUI reports it once with the path and does not
  retry; the CLI calibration commands return 1; G-17 closed.
  Before: 2026-12-03: stage 150 complete. One atomic save and one load policy
  for the 3 calibration files (`CalibrationFileError`, channel and step checks); G-16
  closed; rate bound, `apply()` retry, short poll replies. C-02 write log identical.
  Before: 2026-12-03: stage 140 complete (criterion 7 not met: G-22, G-07).
  Generator trim in `volts-cal.json` (§170); G-12 closed; new G-22, G-23.
  Before: 2026-12-03: stage 145 complete. CH3 ÷10 fault not reproduced after a
  probe reseat (G-14 open, likely the probe ×1/×10 switch); CH3 gain is 1.4 % above the
  others (corrected). 2, 5 mV/div factors by a 10 mV/div transfer: 5 mV/div ±0.35 %,
  2 mV/div ±2 % (G-15); new zero trim; `volts-cal.json` 48 factors. Probes swapped (CH1
  probe on CH3) on the bench.
  Before: 138 (bench data under git), 135 (volts correction), 130 (FNIRSI cross
  check), 125 (generator panel).
* **Next action:** Stage 190, then 200, 210 (written 2026-11-29). The user starts each
  stage.
* **Verification:** 2026-12-03 (stage 180), `uv run pytest -q` in `hantek6254\`: 437 passed
  in 16.80 s. `guishot` PASS.
  Hardware: `gentrim` 6 of 6 PASS, `genpanel` 7 of 8 (stage 140); `gaincheck --small`
  5, 10 mV/div PASS (stage 145); `gaincheck` 0.01–10 V/div
  PASS, `guilive` 12 of 12 PASS (stage 135);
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
| stage-138-bench-data-out-of-scratch | Bench data out of scratch | COMPLETE | 2026-11-29 |
| stage-140-generator-trim | Generator trim | COMPLETE | 2026-12-03 |
| stage-145-ch3-probe-swap-small-ranges | CH3 probe swap and the smallest ranges | COMPLETE | 2026-12-03 |
| stage-150-calibration-files-device-hardening | Calibration file safety and device hardening | COMPLETE | 2026-12-03 |
| stage-160-calibration-file-error-no-retry | A damaged calibration file stops the retry loop | COMPLETE | 2026-12-03 |
| stage-170-gui-error-reporting-status | GUI error reporting and calibration status | COMPLETE | 2026-12-03 |
| stage-180-window-state-persistence | Save and restore the window state | COMPLETE | 2026-12-03 |
| stage-190-split-scope-module | Split scope.py by concern | NOT STARTED | 2026-11-29 |
| stage-200-generator-instruments-ac-first-frame | Generator instruments on the application scope, AC coupling, first frame | NOT STARTED | 2026-11-29 |
| stage-210-records-readme-refresh | Records and README refresh | NOT STARTED | 2026-11-29 |

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
uv run hantek6254
uv run hantek6254 --simulated
```
