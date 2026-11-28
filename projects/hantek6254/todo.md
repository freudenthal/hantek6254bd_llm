# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-11-28

## Current state

* **Active stage:** none.
* **Last action:** 2026-11-28: stage 060 complete. `Calibration` decodes the factory table,
  `acquisition.decode()` gives volts and time, `SimulatedScope` gives the `Scope` interface.
  The compensation output decodes to 0.000 V and 2.000 V. Product `30a979d`.
* **Next action:** Write stage 070 (GUI shell) from `backlog.md`.
* **Verification:** 2026-11-28, `uv run pytest -q` in `hantek6254\`: 100 passed in 0.63 s.
  Hardware: `usbprobe`, `transportcheck`, `capturecheck`, `voltcheck` PASS.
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

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
```
