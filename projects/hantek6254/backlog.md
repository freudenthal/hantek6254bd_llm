# hantek6254 — backlog

**Role:** stages that are not written yet. One line each.
**Cap:** 6 KB.
**Updated:** 2026-11-28

| Planned number | Title | Why it is needed | Depends on |
|---|---|---|---|
| 080 | GUI live acquisition | Real scope in the GUI (the worker thread exists since stage 070). Controls for volts per division, timebase, trigger source, level, and edge. Device connect and disconnect handling. | 070 |
| 090 | Measurements, export, and replay | Peak-to-peak, mean, RMS, frequency, cursors. CSV export. Raw record save and replay (`.hk6254`). Use the upstream JSON format, so upstream sample files load (references/hantek6254bd-mac.md §54). | 080 |
| 100 | Hardware validation | Measure gain, offset, and timing accuracy against a known signal. Record results in `measurements.md`. Closes or updates G-03. | 090 |
| 110 | Packaging and launcher | One-click start on Windows: a desktop shortcut or a frozen executable. | 090 |
| 120 | Signal generator output (optional) | Control the 6254BD generator output, if the upstream references describe it. | 100 |
