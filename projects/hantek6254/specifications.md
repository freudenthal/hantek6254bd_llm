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
* No arbitrary waveform generator (AWG) control in the first release. See `backlog.md`.

## 20. Environment, build, and execution

* **Verification command:** `uv run pytest -q`. Run it in `hantek6254\`. Stage 010 result:
  3 passed, 0.8 s test time, 1.7 s to 2.4 s wall time.
* **Build command:** `uv sync`. Run it in `hantek6254\`. It makes `hantek6254\.venv`.
* **Run command:** none. Stage 070 sets this value.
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
  * Zadig binds WinUSB to the scope. The user runs it with administrator rights. See stage 030.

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
The subpackages are planned.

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

* VID `04B5`, PID `6CDE`. Product name in Windows: `Hantek6000B`.
* Device instance seen on 2026-11-28: `USB\VID_04B5&PID_6CDE\5&242A2F40&0&2`.
* Needs a USB 2.0 high-speed link. Control request `0xB2` returns byte 0 = 1 on a high-speed
  link.
* Configuration 1, interface 0. Bulk OUT endpoint `0x02`, bulk IN endpoint `0x86`. Both
  upstream projects agree. Stage 030 reads the descriptors of our scope to confirm.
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
* Upstream tested maxima: 1 GSa/s and 65536 points with 1 channel, 500 MSa/s and 32768 points
  with 2 channels, 250 MSa/s and 16384 points with 4 channels. Source: hantek6254bd-mac
  README.
* PCB revision 105 needs other ADC full-scale values (libhantek6xx4). The revision is in the ID
  string, characters 14–18. ASSUMPTION: our unit is not revision 105. Stage 030 or 040 reads it.

### 43. Windows driver state on 2026-11-28

* The device is bound to the Hantek service `Oscilloscope`, file
  `C:\Windows\System32\drivers\Hantek6000BAMD64.SYS`.
* Code Integrity event 3111 blocks the load: "not compatible with hypervisor enforcement".
* Driver store packages: `oem213.inf` (legacy) and `oem219.inf` (universal). Both are
  version 3.4.7.0.
