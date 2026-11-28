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

## 30. Instruments

| Instrument | Path | Purpose |
|---|---|---|
| `usbprobe` | `.llm/instruments/usbprobe/usbprobe.py` | Hardware check. Finds the scope through libusb, prints the descriptors, does the vendor wake, the ping, and the `0x1580` and `0x15E0` info reads. Read only: no bulk transfer. Exit 0 = PASS. |

## 40. How to run

Hardware check, from the workspace root, with the scope connected:

```
cd C:\Users\greenblob\Documents\hantek
uv run --project hantek6254 python .llm\instruments\usbprobe\usbprobe.py
```

Unit tests:

```
cd C:\Users\greenblob\Documents\hantek\hantek6254
uv sync
uv run pytest -q
```
