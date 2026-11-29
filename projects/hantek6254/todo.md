# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-11-28

## Current state

* **Active stage:** none.
* **Last action:** 2026-11-28: stage 107 complete. 4-input fine gain codes by channel and ADC
  input; ADC power-down in the route; unused channel in lane 4. G-09 closed; G-10 new (CH1,
  CH2 not checked after the change).
* **Next action:** The user chooses the next stage from `backlog.md` (110 packaging), or runs
  the stage 107 optional fixes (probes on CH1, CH2).
* **Verification:** 2026-11-28, `uv run pytest -q` in `hantek6254\`: 239 passed in 5.95 s.
  Hardware: `accuracy inputs interleave amplitude gain --signal 3,4` all PASS; `trigger`
  3 marginal FAILs (G-10). `guilive` step 7 frame rate is still not verified (stage 100).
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

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
uv run hantek6254
uv run hantek6254 --simulated
```
