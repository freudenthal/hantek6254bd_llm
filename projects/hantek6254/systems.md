# hantek6254 — systems

**Role:** index of `systems/`. One line per system. No content.
**Cap:** 6 KB.
**Updated:** 2026-12-03 (stage 210)

| System | File | Responsibility |
|---|---|---|
| USB transport | `systems/usb-transport.md` | Open the scope, start-up, framed commands, raw calibration read. |
| Device | `systems/device.md` | Front end, ADC routing, sample rate, depth, edge trigger, raw frame capture, calibration table, per-unit files (zero trim, gain match, volts correction), generator and generator trim. |
| Acquisition | `systems/acquisition.md` | Raw frame to volts and time, `ScopeDevice` interface, simulated device. |
| Analysis | `systems/analysis.md` | Measurements, `.hk6254` record files (upstream format), CSV export. |
| GUI | `systems/gui.md` | Main window, plot, Run/Stop/Single, controls, measurements, cursors, File menu and replay, worker thread, reconnect, run command, calibration commands, error reporting, window state. |

<!-- Each systems/<name>.md holds:
     * Files
     * Responsibility
     * Inputs and outputs
     * Depends on
     Cap each file at 40 KB. -->
