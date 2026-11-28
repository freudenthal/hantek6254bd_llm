# hantek6254 — closed known gaps

**Role:** gaps that are closed. Append only.
**Cap:** 40 KB.
**Updated:** 2026-11-28

| ID | Gap | Closed on | Closed by | How |
|---|---|---|---|---|
| G-04 | The product has no license file. | 2026-11-28 | stage-010 | MIT `LICENSE` added. See `decisions.md` §50. |
| G-01 | The scope is bound to the Hantek service `Oscilloscope`. HVCI blocks that driver. | 2026-11-28 | stage-030 | Zadig 2.9 bound WinUSB. `usbprobe` PASS before and after a replug. |
| G-02 | The Hantek packages `oem213.inf` and `oem219.inf` stay in the driver store and can bind again. | 2026-11-28 | stage-030 | The user removed both with `pnputil /delete-driver /uninstall`. WinUSB stays bound. `usbprobe` PASS. |
