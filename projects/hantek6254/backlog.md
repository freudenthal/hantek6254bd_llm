# hantek6254 — backlog

**Role:** stages that are not written yet. One line each.
**Cap:** 6 KB.
**Updated:** 2026-11-28

| Planned number | Title | Why it is needed | Depends on |
|---|---|---|---|
| 050 | Device settings and raw capture | Set channels, volts per division, coupling, timebase, and trigger. Arm, wait, and read one raw frame in 1, 2, and 4 channel modes. | 040 |
| 060 | Calibration decode and simulated device | Turn raw samples into volts with the calibration table. Add a simulated device with the same interface, for the GUI and the tests. | 050 |
| 070 | GUI shell | PyQt6 window with a pyqtgraph plot of 4 channels, run, stop, and single, on the simulated device. Sets the run command. Writes the end-user `README.md`. | 060 |
| 080 | GUI live acquisition | Worker thread for USB I/O (I-04). Controls for volts per division, timebase, trigger source, level, and edge. Device connect and disconnect handling. | 070 |
| 090 | Measurements, export, and replay | Peak-to-peak, mean, RMS, frequency, cursors. CSV export. Raw record save and replay (`.hk6254`). Use the upstream JSON format, so upstream sample files load (references/hantek6254bd-mac.md §54). | 080 |
| 100 | Hardware validation | Measure gain, offset, and timing accuracy against a known signal. Record results in `measurements.md`. Closes or updates G-03. | 090 |
| 110 | Packaging and launcher | One-click start on Windows: a desktop shortcut or a frozen executable. | 090 |
| 120 | Signal generator output (optional) | Control the 6254BD generator output, if the upstream references describe it. | 100 |
