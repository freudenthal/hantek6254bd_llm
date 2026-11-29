# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-11-28

## Current state

* **Active stage:** none.
* **Last action:** 2026-11-28: stage 080 complete. `uv run hantek6254` uses the real scope
  with channel, timebase, and trigger controls, and connects again after a disconnect.
  `--simulated` uses the simulator. Product `6974d8b`.
* **Next action:** Write stage 090 (measurements, export, replay) from `backlog.md`.
* **Verification:** 2026-11-28, `uv run pytest -q` in `hantek6254\`: 126 passed in 2.58 s.
  Hardware: `voltcheck`, `guilive --replug` PASS. `guishot` PASS.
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

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
uv run hantek6254
uv run hantek6254 --simulated
```
