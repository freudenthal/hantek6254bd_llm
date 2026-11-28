# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-11-28

## Current state

* **Active stage:** none — between stages. The next stage is 050 (not written yet).
* **Last action:** 2026-11-28: stage 040 complete. `hantek6254.usb.Transport` opens the scope,
  runs the start-up, and reads the calibration. Product `633d23c`.
* **Next action:** Write the stage 050 file from `backlog.md` (device settings and raw capture).
  Use `templates/` and references §40–§53. Then start it.
* **Verification:** 2026-11-28, `uv run pytest -q` in `hantek6254\`: 24 passed in 0.49 s.
  Hardware: `usbprobe` and `transportcheck` PASS.
* **Blocked on:** nothing.
* **Uncommitted work:** none.

## Stage status

| Stage | Title | Status | Updated |
|---|---|---|---|
| stage-010-product-skeleton | Product skeleton | COMPLETE | 2026-11-28 |
| stage-020-protocol-references | Protocol references | COMPLETE | 2026-11-28 |
| stage-030-winusb-bind | Bind WinUSB and probe the scope | COMPLETE | 2026-11-28 |
| stage-040-usb-transport | USB transport | COMPLETE | 2026-11-28 |

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
```
