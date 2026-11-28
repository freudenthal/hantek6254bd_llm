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
* Needs a USB 2.0 high-speed link.
* ASSUMPTION: bulk OUT endpoint `0x02`, bulk IN endpoint `0x86`. Source: hantek6254bd-mac
  `usb_transport.py`. Stage 030 verifies this from the descriptors.
* ASSUMPTION: vendor control requests `0xEA` (wake), `0xA2` (memory read, calibration at wValue
  `0x1600`, 1154 bytes), `0xB2`, `0xB3`. Source: same file. Stage 020 records the full list.
* ASSUMPTION: the FPGA loads its own bitstream from on-board flash. The host does not upload
  firmware. Stage 020 verifies this from the upstream code.

### 42. Hardware facts

* ADC: HMCAD1511. FPGA: Xilinx Spartan-6 XC6SLX16. Source: sigrok wiki. ASSUMPTION: not
  checked on this unit.
* Upstream tested maxima: 1 GSa/s with 1 channel, 500 MSa/s with 2 channels, 250 MSa/s with 4
  channels. Source: hantek6254bd-mac README.

### 43. Windows driver state on 2026-11-28

* The device is bound to the Hantek service `Oscilloscope`, file
  `C:\Windows\System32\drivers\Hantek6000BAMD64.SYS`.
* Code Integrity event 3111 blocks the load: "not compatible with hypervisor enforcement".
* Driver store packages: `oem213.inf` (legacy) and `oem219.inf` (universal). Both are
  version 3.4.7.0.
