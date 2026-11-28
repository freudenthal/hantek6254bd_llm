# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-11-28

## Current state

* **Active stage:** stage-030-winusb-bind (IN PROGRESS).
* **Last action:** 2026-11-28: stage 020 complete. Protocol references written:
  `references/hantek6254bd-mac.md` and `references/libhantek6xx4.md`. No product change.
* **Next action:** Start stage 030. It needs the user: an administrator PowerShell to remove the
  Hantek driver packages, and Zadig to bind WinUSB. Show the commands. Do not run them.
* **Verification:** 2026-11-28, `uv run pytest -q` in `hantek6254\`: 3 passed in 0.68 s.
* **Blocked on:** the user: `pnputil /delete-driver oem213.inf` and `oem219.inf` (admin), G-02.
  WinUSB bind, probe, replug, and docs are done.
* **Uncommitted work:** none.

## Stage status

| Stage | Title | Status | Updated |
|---|---|---|---|
| stage-010-product-skeleton | Product skeleton | COMPLETE | 2026-11-28 |
| stage-020-protocol-references | Protocol references | COMPLETE | 2026-11-28 |
| stage-030-winusb-bind | Bind WinUSB and probe the scope | IN PROGRESS | 2026-11-28 |
| stage-040-usb-transport | USB transport | NOT STARTED | 2026-11-28 |

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
```
