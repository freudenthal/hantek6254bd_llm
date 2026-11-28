# hantek6254 — glossary

**Role:** terms. One term, one meaning. Definitions only.
**Cap:** 40 KB.
**Updated:** 2026-11-28

| Term | Meaning | Do not confuse with |
|---|---|---|
| 6254BD | The Hantek 6254BD USB oscilloscope: 4 channels, 250 MHz, 1 GSa/s, with a signal generator output. | 6022BE, a different Hantek model that OpenHantek supports. |
| HVCI | Hypervisor-protected Code Integrity. Windows shows it as "Memory Integrity" under Core isolation. | Driver signature enforcement, a separate check. |
| WinUSB | The Microsoft inbox USB driver `winusb.sys`. A user-mode program uses it through libusb. | libusbK and libusb-win32, other drivers that Zadig can install. |
| libusb | The user-mode USB library `libusb-1.0.dll`. pyusb calls it. | pyusb, the Python wrapper. |
| Zadig | A Windows tool that binds a driver such as WinUSB to one USB device. | — |
| Vendor wake | The vendor control request `0xEA` that the scope needs before an FPGA reset. | — |
| Frame | One acquisition: the samples of all active channels for one trigger. | Record, the saved file of one or more frames. |
| Calibration table | The 1154 bytes that the scope stores and that the host reads with request `0xA2`, wValue `0x1600`. | — |
| Simulated device | A Python object that gives the device interface and makes synthetic frames. It needs no hardware. | Replay, which plays back a saved raw record. |
| Raw record | A file with unconverted ADC samples and the settings that made them. Extension `.hk6254`. | CSV export, which holds volts. |
| Hardware check | A manual test that needs the scope connected. It is not part of the verification command. | Unit test, which needs no hardware. |
