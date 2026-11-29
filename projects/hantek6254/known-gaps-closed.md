# hantek6254 — closed known gaps

**Role:** gaps that are closed. Append only.
**Cap:** 40 KB.
**Updated:** 2026-11-28

| ID | Gap | Closed on | Closed by | How |
|---|---|---|---|---|
| G-04 | The product has no license file. | 2026-11-28 | stage-010 | MIT `LICENSE` added. See `decisions.md` §50. |
| G-01 | The scope is bound to the Hantek service `Oscilloscope`. HVCI blocks that driver. | 2026-11-28 | stage-030 | Zadig 2.9 bound WinUSB. `usbprobe` PASS before and after a replug. |
| G-02 | The Hantek packages `oem213.inf` and `oem219.inf` stay in the driver store and can bind again. | 2026-11-28 | stage-030 | The user removed both with `pnputil /delete-driver /uninstall`. WinUSB stays bound. `usbprobe` PASS. |
| G-03 | The upstream protocol was tested on one 6254BD on macOS only. Gain, bandwidth, and interleave accuracy are not verified. | 2026-11-28 | stage-100 | `accuracy` sweeps: gain of CH1 and CH2 correct at 0.5–10 V/div; time base within 0.0004 %; trigger index fixed. What is still wrong or not verified is in G-05, G-06, G-07. |
