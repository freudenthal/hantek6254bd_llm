# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-11-29

## Current state

* **Active stage:** none.
* **Last action:** 2026-11-29: stage 138 complete. The `export` inputs and raw passes are
  under git in `.llm/instruments/crosscheck/data/` (`gaincheck --keep` adds a run);
  `measurements.md` sharded; done-stage scratch deleted.
  Before: stage 135 complete. Per-unit volts factor for each
  channel and range (`volts-cal.json`, decision §160): 0.01–10 V/div within ±0.5 % of the
  FNIRSI meter. G-13 closed; new G-14 (Hantek CH3 low-range path intermittent) and G-15
  (2, 5 mV/div about ±2 %). Hantek CH1 is on the compensation output now.
  Before: stage 130 (FNIRSI cross check), 125 (generator panel).
* **Next action:** Stage 140 (generator trim, bench). Then 145, 150, 160, 170, 180, 190,
  200, 210 (written 2026-11-29 after a code and records review). The user starts each stage.
  Stage 138 is COMPLETE: the `export` inputs and raw passes are under git in
  `.llm/instruments/crosscheck/data/`; `measurements.md` is an index of two shards.
* **Verification:** 2026-11-29 (stage 138), `uv run pytest -q` in `hantek6254\`: 322 passed
  in 8.70 s.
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
| stage-138-bench-data-out-of-scratch | Bench data out of scratch | COMPLETE | 2026-11-29 |
| stage-140-generator-trim | Generator trim | NOT STARTED | 2026-11-29 |
| stage-145-ch3-probe-swap-small-ranges | CH3 probe swap and the smallest ranges | NOT STARTED | 2026-11-29 |
| stage-150-calibration-files-device-hardening | Calibration file safety and device hardening | NOT STARTED | 2026-11-29 |
| stage-160-calibration-file-error-no-retry | A damaged calibration file stops the retry loop | NOT STARTED | 2026-11-29 |
| stage-170-gui-error-reporting-status | GUI error reporting and calibration status | NOT STARTED | 2026-11-29 |
| stage-180-window-state-persistence | Save and restore the window state | NOT STARTED | 2026-11-29 |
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
