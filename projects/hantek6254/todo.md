# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-11-28

## Current state

* **Active stage:** none.
* **Last action:** 2026-11-28: stage 105 complete. Amplitude table (EEPROM `0x1B00`) with
  cmd `0x1E` stream gains; zero trim with `hantek6254 --zero-cal`. G-05 closed; G-06
  narrowed; G-08 new.
* **Next action:** The user runs `uv run hantek6254 --zero-cal` with all inputs open (CH1,
  CH2 are not trimmed yet). Then the user chooses the next stage from `backlog.md` (106 gain
  match, or 110 packaging).
* **Verification:** 2026-11-28, `uv run pytest -q` in `hantek6254\`: 215 passed in 3.66 s.
  Hardware: `accuracy` with the trim (known FAILs G-06, G-08). `guilive` step 7 frame rate is
  still not verified (stage 100).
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

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
uv run hantek6254
uv run hantek6254 --simulated
```
