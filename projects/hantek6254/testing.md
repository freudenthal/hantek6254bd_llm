# hantek6254 — testing

**Role:** how the project is verified. Check registry and instruments.
**Cap:** 40 KB.
**Updated:** 2026-11-28

## 10. Verification method

The verification command is `uv run pytest -q`, run in `hantek6254\`. It runs the unit tests. Unit tests need no hardware
(invariant I-03).

A hardware check needs the scope on a USB 2.0 high-speed port. A hardware check is manual. It is
not part of the verification command. Record each hardware check result in `measurements.md`.

## 20. Check registry

| Check | What it proves | Where it runs |
|---|---|---|
| `tests/test_smoke.py::test_version` | The package imports and has version 0.1.0. | Verification command |
| `tests/test_smoke.py::test_libusb_backend_loads` | pyusb imports and `libusb-1.0.dll` from `libusb_package` loads. | Verification command |
| `tests/test_smoke.py::test_gui_libraries_import` | PyQt6 and pyqtgraph import. | Verification command |
| `tests/test_transport.py::test_startup_order_matches_reference` | The start-up transfers and SPI delays match references/hantek6254bd-mac.md §30, in order. | Verification command |
| `tests/test_transport.py` (error tests) | Missing device → `DeviceNotFound`; claim failure or libusb `-3`/`-6`/`-12` → `DeviceAccessError`; ping byte 0 ≠ 1 → `LinkSpeedError`; disconnect `-4` → `DeviceNotFound`; other → `TransportError`. The transport is closed after a failed open. | Verification command |
| `tests/test_transport.py` (other tests) | Find by VID/PID with the given backend, configuration only when not 1, context manager, kept replies, calibration read of 1154 bytes, short reply error. 21 tests in the file. | Verification command |
| `tests/test_timing.py` | Lane count, depth limits, `sampling_clock()` (divider 2 = divide by 2.5, multiplier above 125 MSa/s, rejects), `max_rate()`, `capture_window()`. 20 tests. | Verification command |
| `tests/test_scope.py` | Command lists of `initialize_frontend()`, `apply()` (1, 2, 4 inputs; second call sends nothing), `arm()`, `poll()` (not done, triggered, not triggered in normal mode) against the upstream code. Calibration signature, start address, trigger index, frame de-interleave, invalid settings. 30 tests. | Verification command |

## 30. Instruments

| Instrument | Path | Purpose |
|---|---|---|
| `capturecheck` | `.llm/instruments/capturecheck/capturecheck.py` | Hardware check of the product `Scope`. Default: auto captures in 1, 2, 3, 4 channel modes, smallest and largest depth; checks the frame shape and a second `read_frozen()`. `--signal [--scale V/div] [--pp LO HI]`: 5 rising-edge captures of the probe compensation output; checks peak-to-peak, 980–1020 Hz, and trigger index within 10 samples of an edge. Exit 0 = PASS. |
| `transportcheck` | `.llm/instruments/transportcheck/transportcheck.py` | Hardware check of the product `Transport`. Open and start-up time, ID string, FPGA version, 3 calibration reads (2 in one session, 1 after reopen) compared, signature check. Saves `scratch/transportcheck/calibration.bin`. Exit 0 = PASS. |
| `usbprobe` | `.llm/instruments/usbprobe/usbprobe.py` | Hardware check. Finds the scope through libusb, prints the descriptors, does the vendor wake, the ping, and the `0x1580` and `0x15E0` info reads. Read only: no bulk transfer. Exit 0 = PASS. |

## 40. How to run

Hardware check, from the workspace root, with the scope connected:

```
cd C:\Users\greenblob\Documents\hantek
uv run --project hantek6254 python .llm\instruments\usbprobe\usbprobe.py
uv run --project hantek6254 python .llm\instruments\transportcheck\transportcheck.py
uv run --project hantek6254 python .llm\instruments\capturecheck\capturecheck.py
uv run --project hantek6254 python .llm\instruments\capturecheck\capturecheck.py --signal --scale 1.0 --pp 1.8 2.2
```

Unit tests:

```
cd C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
```
