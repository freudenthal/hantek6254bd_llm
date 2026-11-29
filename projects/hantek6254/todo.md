# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-11-28

## Current state

* **Active stage:** none.
* **Last action:** 2026-11-28: stage 100 complete. Accuracy sweeps (`accuracy`), trigger
  index from the end address (within 1 sample to 250 MSa/s), upstream sample record loaded.
  G-03 closed; G-05, G-06, G-07 open.
* **Next action:** The user chooses the next stage from `backlog.md` (105 accuracy
  corrections, or 110 packaging).
* **Verification:** 2026-11-28, `uv run pytest -q` in `hantek6254\`: 194 passed in 4.32 s.
  Hardware: `accuracy` (known FAILs G-05, G-06). `guilive` 1–6, 8–12 PASS; step 7 frame rate
  not verified (CPU load from another project, also FAIL with the stage 090 code).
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

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
uv run hantek6254
uv run hantek6254 --simulated
```
