# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-11-28

## Current state

* **Active stage:** none — between stages. The next stage is stage-040-usb-transport.
* **Last action:** 2026-11-28: stage 030 complete. WinUSB bound with Zadig 2.9, Memory Integrity
  on. Hantek packages removed. `usbprobe` PASS before and after a replug.
* **Next action:** Start stage 040 (USB transport in the product).
* **Verification:** 2026-11-28, `uv run pytest -q` in `hantek6254\`: 3 passed in 0.46 s.
  Hardware: `usbprobe` PASS.
* **Blocked on:** nothing.
* **Uncommitted work:** none.

## Stage status

| Stage | Title | Status | Updated |
|---|---|---|---|
| stage-010-product-skeleton | Product skeleton | COMPLETE | 2026-11-28 |
| stage-020-protocol-references | Protocol references | COMPLETE | 2026-11-28 |
| stage-030-winusb-bind | Bind WinUSB and probe the scope | COMPLETE | 2026-11-28 |
| stage-040-usb-transport | USB transport | NOT STARTED | 2026-11-28 |

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
```
