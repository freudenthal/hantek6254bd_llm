# hantek6254 — stage tracker

**Role:** where the work is now. Read first. Write last.
**Cap:** 6 KB. Move history to the stage run logs.
**Updated:** 2026-11-28

## Current state

* **Active stage:** none.
* **Last action:** 2026-11-28: stage 110 complete. `hantek6254-gui.exe` (no console),
  `--install-shortcut` / `--remove-shortcut`, icon, log file and error box. Shortcuts are
  installed on this PC. Before: stage 107 (4-input gain match, G-09, G-10 closed, G-11 new).
* **Next action:** Start stage 115 (zoom and scroll on the time axis; written 2026-11-28 on
  the user's request). After it: backlog 120, or a DC check with a multimeter for the
  absolute gain (not in the backlog yet).
* **Verification:** 2026-11-28, `uv run pytest -q` in `hantek6254\`: 248 passed in 6.01 s.
  Hardware: `accuracy` with the match, `--signal 1,2` all PASS; `--signal 3,4` all PASS
  except 3 marginal trigger cases (G-11). `guilive` step 7 frame rate is still not verified (stage 100).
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
| stage-110-launcher | Launcher | COMPLETE | 2026-11-28 |
| stage-115-time-zoom | Zoom and scroll on the time axis | NOT STARTED | 2026-11-28 |

## Key commands

```
# Run them in C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
uv run hantek6254
uv run hantek6254 --simulated
```
