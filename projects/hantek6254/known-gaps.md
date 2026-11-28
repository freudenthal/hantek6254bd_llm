# hantek6254 — known gaps

**Role:** open defects and missing work. Move a closed item to `known-gaps-closed.md`.
**Cap:** 40 KB.
**Updated:** 2026-11-28

| ID | Gap | Impact | Found on | Planned stage |
|---|---|---|---|---|
| G-01 | The scope is bound to the Hantek service `Oscilloscope`. HVCI blocks that driver. | No program can open the scope. | 2026-11-28 | stage-030 |
| G-02 | The Hantek packages `oem213.inf` and `oem219.inf` stay in the driver store. They are Microsoft-signed and can rank above the Zadig WinUSB package. | Windows can bind the Hantek driver again after a replug or an update. | 2026-11-28 | stage-030 |
| G-03 | The upstream protocol was tested on one 6254BD on macOS only. Gain, bandwidth, and interleave accuracy are not verified. | Voltage readings can be wrong. | 2026-11-28 | stage-100 (backlog) |
| G-04 | The product has no license file. | The repository cannot be shared until the user picks a license. | 2026-11-28 | stage-010 |
