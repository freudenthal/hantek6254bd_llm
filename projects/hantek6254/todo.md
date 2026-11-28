# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-11-28

## Current state

* **Active stage:** none — between stages. The next stage is stage-010-product-skeleton.
* **Last action:** 2026-11-28: project created. The product repository `hantek6254\` exists, with
  `git init` and no commits. Stages 010 to 040 are written. Stages 050 to 120 are in
  `backlog.md`.
* **Next action:** Start stage 010. Ask the user which license to use.
* **Verification:** not run. The verification command is `none` until stage 010.
* **Blocked on:** nothing.
* **Uncommitted work:** none.

## Stage status

| Stage | Title | Status | Updated |
|---|---|---|---|
| stage-010-product-skeleton | Product skeleton | NOT STARTED | 2026-11-28 |
| stage-020-protocol-references | Protocol references | NOT STARTED | 2026-11-28 |
| stage-030-winusb-bind | Bind WinUSB and probe the scope | NOT STARTED | 2026-11-28 |
| stage-040-usb-transport | USB transport | NOT STARTED | 2026-11-28 |

## Key commands

```
# Stage 010 sets these. Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
```
