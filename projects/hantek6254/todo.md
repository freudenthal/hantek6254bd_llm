# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-11-28

## Current state

* **Active stage:** none.
* **Last action:** 2026-11-28: stage 050 complete. `hantek6254.device.Scope` applies settings,
  arms an edge trigger, and reads raw frames. Edge capture of the 2 V, 1 kHz compensation
  output is correct. Product `c4f1b67`.
* **Next action:** Write stage 060 (calibration decode and simulated device) from `backlog.md`.
* **Verification:** 2026-11-28, `uv run pytest -q` in `hantek6254\`: 74 passed in 0.84 s.
  Hardware: `usbprobe`, `transportcheck`, `capturecheck` PASS.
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

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
```
