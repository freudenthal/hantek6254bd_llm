# hantek6254 — specifications

**Role:** scope, environment, directory layout, and external interfaces. The other reference
files are listed in `.llm/handbook.md` §2.
**Cap:** 40 KB. Promote a section to its own file before you reach the cap.
**Updated:** 2026-11-28

## 10. Purpose and scope

Operate a Hantek 6254BD on Windows 11 with Memory Integrity on. Supply these items:

* A Python package `hantek6254` with a USB transport, device control, acquisition, and
  calibration.
* A simulated device that gives the same interface as the real device.
* A PyQt6 GUI with live display of 4 channels, run, stop, single, trigger, and timebase controls.
* Measurements, CSV export, and raw capture save and replay.

### 11. Non-goals

* No use of the Hantek kernel driver, `HTHardDll.dll`, or the other Hantek DLLs.
* No disabling of Memory Integrity, test signing, or driver signature enforcement.
* No support for other Hantek models in this project. A later project can add them.
* No Linux or macOS packaging. The code can stay portable, but nobody tests it there.
* No arbitrary waveform (file) download for the generator. Stage 120 gives sine, square,
  ramp, and DC from Python; backlog 125 adds the window controls.

## 20. Environment, build, and execution

* **Verification command:** `uv run pytest -q`. Run it in `hantek6254\`. Stage 106 result:
  234 passed in 5.79 s.
* **Build command:** `uv sync`. Run it in `hantek6254\`. It makes `hantek6254\.venv`.
* **Run command:** `uv run hantek6254`. Run it in `hantek6254\`. It uses the real scope.
  `uv run hantek6254 --simulated` uses the simulated device. `uv run hantek6254 <file.hk6254>`
  opens a record at start. `uv run hantek6254 --zero-cal` measures the zero trim with all
  inputs open (stage 105). `uv run hantek6254 --gain-cal` measures the gain match with the
  probe compensation output (stage 106).
* **Toolchain and versions:**
  * Windows 11 Pro 10.0.26200, x64. Memory Integrity on.
  * Python 3.12.0 at `C:\Program Files\Python312\python.exe`.
  * uv (WinGet install) manages the project virtual environment.
  * Git at `C:\Program Files\Git\cmd\git.exe`. CMake is installed. No C compiler is installed.
  * Global Python already has PyQt6 6.5.3, numpy 1.26.4, scipy 1.15.2, pytest 9.1.1. The project
    environment must declare its own dependencies. Do not rely on the global packages.
  * `.python-version` pins 3.12. uv uses the global Python 3.12.0 for `.venv`. Without the pin,
    uv picked a uv-managed CPython 3.13.15.
  * Project dependencies, locked in `uv.lock` on 2026-11-28: pyusb 1.3.1, libusb-package
    1.0.30.1, numpy 2.5.5, PyQt6 6.12.1, pyqtgraph 0.14.0. Development: pytest 9.2.0.
  * `libusb-package` supplies `libusb-1.0.dll` for Windows. Verified by
    `tests/test_smoke.py::test_libusb_backend_loads`.
  * Zadig 2.9 bound WinUSB to the scope on 2026-11-28. The user runs it with administrator rights.
  If the scope goes to a new USB port, run Zadig again for that port.

## 30. Directory layout

Workspace root: `C:\Users\greenblob\Documents\hantek\`.

```
hantek\
├── .llm\                          Workspace documents. Own repository.
├── hantek6254\                    Product repository. Created 2026-11-28.
├── Hantek-6000_Ver2.2.7_D20220325\ Vendor software, drivers, SDK, and manuals. Read only.
├── hantekdriver\                  Vendor driver, newer package. Read only. HVCI blocks it.
└── hanteksdk\                     Copy of the vendor SDK. Read only.
```

Product layout. Stage 010 made `pyproject.toml`, `uv.lock`, `.python-version`, `.gitignore`,
`LICENSE`, `THIRD_PARTY_NOTICES.md`, `src\hantek6254\__init__.py`, and `tests\test_smoke.py`.
Stage 040 made `src\hantek6254\usb\` and `tests\fake_usb.py`, `tests\test_transport.py`. Stage
050 made `src\hantek6254\device\` and `tests\test_timing.py`, `tests\test_scope.py`. Stage 060
made `device\calibration.py`, `src\hantek6254\acquisition\` (decode, interface, simulated
device), and `tests\test_calibration.py`, `tests\test_decode.py`, `tests\test_simulated.py`. Stage 070
made `src\hantek6254\gui\`, `tests\test_gui.py`, `README.md`, and the `hantek6254` script entry.
Stage 080 made `gui\controls.py` and `tests\test_controls.py`. Stage 090 made
`src\hantek6254\analysis\`, `gui\cursors.py`, `tests\test_measure.py`, `tests\test_records.py`.

```
hantek6254\
├── pyproject.toml
├── README.md                      End-user documentation.
├── THIRD_PARTY_NOTICES.md         Upstream license notices.
├── src\hantek6254\
│   ├── usb\                       Transport: open, control transfers, bulk reads.
│   ├── device\                    Scope commands, settings, calibration.
│   ├── acquisition\               Frames, decode to volts, simulated device.
│   ├── analysis\                  Measurements, export, replay.
│   └── gui\                       PyQt6 and pyqtgraph application.
└── tests\                         Unit tests. No hardware.
```

## 40. External interfaces and data formats

### 41. USB device

* VID `04B5`, PID `6CDE`. Product name in Windows: `Hantek6000B` with the Hantek driver,
  `DSO Device` with WinUSB.
* Device instances: `USB\VID_04B5&PID_6CDE\5&242A2F40&0&1` (in use, WinUSB) and `...&0&2`
  (another port, old Hantek binding, not present). The device has no serial string, so Windows
  makes one instance per port.
* Needs a USB 2.0 high-speed link. Control request `0xB2` returns byte 0 = 1 on a high-speed
  link.
* Descriptors, read by `usbprobe` on 2026-11-28: bcdUSB `0200`, device class `00`,
  bMaxPacketSize0 64, bcdDevice `0000`, 1 configuration. Manufacturer string `'ODM   '`, product
  string `'DSO Device '`, no serial string. Configuration 1: 1 interface, bmAttributes `A0`,
  MaxPower 500 mA. Interface 0 alt 0: class `FF/00/00`, 2 endpoints. Bulk OUT `0x02` and bulk IN
  `0x86`, wMaxPacketSize 512 each. Link speed: high speed.
* WinUSB results (stage 030): the vendor wake `0xEA` STALLs with errno 32, libusb code `-9`, the
  same as upstream. The ping `0xB2` reply is 1 byte (`01`), not 10.
* ID string (`0xA2`/`0x1580`) of our unit: fields separated by `FF`: `DSO`, `6000`, `V1.00`,
  `D1.00`, `M003C00364D102812022121220221212T001`. The `V1.00` field is at characters 14–18.
  The libhantek6xx4 serial position (characters 20–27) holds `D1.00.M0`, not a serial number.
  The `0x15E0` reply: `00 00 A5 03 FF FF AB AB`.
* Stage 040 verified the full start-up (references §30, steps 1–10) on this scope: three resets,
  the 512-byte reset reply (repeats `05 E0`, so FPGA version `0xE005` if libhantek6xx4 is right),
  the 5 SPI wake writes (accepted), and the 1154-byte calibration read (same bytes on 3 reads).
  Open and start-up take 42.6 ms. Only the calibration blocks that §60 names are set; the other
  words are `0xFFFF`.
* Vendor control requests: `0xEA` wake (OUT, can STALL), `0xB3` begin command (OUT, 10 bytes),
  `0xB2` ready and link check (IN, 10 bytes), `0xA2` info read (IN; wValue `0x1580` ID string
  71 bytes, `0x15E0` 8 bytes, `0x1600` calibration 1154 bytes), `0xF1` bitstream flash read (IN,
  wValue `0x1E00`, 64 bytes per read). Full protocol: `.llm/references/hantek6254bd-mac.md`
  and `.llm/references/libhantek6xx4.md`.
* Every bulk OUT command is framed as `0xB3`, then `0xB2`, then the bulk write. Command replies
  are bulk IN reads of 512 bytes.
* The host uploads no firmware and no bitstream. The FPGA bitstream is in a 512 KiB on-board
  flash. Evidence: neither upstream project uploads an image, and Windows listed the scope as
  PID `6CDE` while its driver was blocked. See the references, §70.
* Calibration table: 577 LE uint16 words. Word 576 = `0xFBCF`. It holds offset (DAC midpoint)
  data only, not gain data.

### 42. Hardware facts

* ADC: HMCAD1511 (SPI chip select 4). PLL: ADF4360-2 (chip select 2). Front-end relays: shift
  register (chip select 1). Source: libhantek6xx4 `hantek_usb.h`.
* FPGA: Xilinx Spartan-6 XC6SLX16. Source: sigrok wiki. ASSUMPTION: not checked on this unit.
  The upstream code does not name the FPGA.
* Base sample clock 125 MHz. The HMCAD1511 interleaves to 1 GSa/s in total.
* Sample memory: 65536 bytes. Depth per channel: 4096 to 65536, with depth × lanes ≤ 65536.
* Samples: unsigned 8-bit. 25 codes per division. Code 128 is the centre.
* Probe compensation output of this unit: 0 to 2.0 V square wave, 1000 Hz (stage 050). The
  upstream SAMPLE output reads about 0.2 V. ASSUMPTION: the 2.0 V amplitude is not a reference
  (G-03).
* Upstream tested maxima: 1 GSa/s and 65536 points with 1 channel, 500 MSa/s and 32768 points
  with 2 channels, 250 MSa/s and 16384 points with 4 channels. Source: hantek6254bd-mac
  README.
* PCB revision 105 needs other ADC full-scale values (libhantek6xx4). The revision is in the ID
  string, characters 14–18. Our unit reads `V1.00`, so revision 100 with the libhantek6xx4
  parse. ASSUMPTION: the `V1.00` field is the PCB revision. The rest of the ID string does not
  match the libhantek6xx4 layout (see §41).

### 43. Windows driver state

* Since 2026-11-28 10:48 (stage 030): instance `...&0&1` is bound to service `WinUSB` through
  `oem220.inf` (Zadig 2.9, provider libwdi, version 6.1.7600.16385, libwdi self-signed
  catalog). Status OK. Device class `USBDevice`. The binding stayed after a replug on the same
  port. Memory Integrity stays on. No Code Integrity event 3111 after the bind.
* Before: the device was bound to the Hantek service `Oscilloscope`, file
  `C:\Windows\System32\drivers\Hantek6000BAMD64.SYS`. Code Integrity event 3111 blocked the
  load: "not compatible with hypervisor enforcement".
* The user removed the Hantek driver store packages `oem213.inf` and `oem219.inf` (version
  3.4.7.0) on 2026-11-28 with `pnputil /delete-driver ... /uninstall`. `Hantek6000BAMD64.SYS`
  is gone. The service key `Oscilloscope` stays in the registry, with no driver file. The vendor
  copies stay in the workspace folders. The only driver package for `04B5:6CDE` is now
  `oem220.inf` (WinUSB).
* The other port instance `...&0&2` (not present) still records the old Hantek binding. To
  remove the record (optional, administrator):
  `pnputil /remove-device "USB\VID_04B5&PID_6CDE\5&242A2F40&0&2"`.
