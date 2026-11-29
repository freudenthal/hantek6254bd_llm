# hantek6254 — decisions

**Role:** what we chose and why. Append only. Number in tens.
**Cap:** 40 KB.
**Updated:** 2026-11-28

## 10. Do not use the Hantek kernel driver

* **Date:** 2026-11-28
* **Decision:** Use the Microsoft WinUSB driver and libusb. Do not install or load the Hantek
  driver.
* **Why:** Memory Integrity blocks `Hantek6000BAMD64.SYS` (Code Integrity event 3111, failure
  bitmap 0x2). All three vendor copies of the x64 driver have a section alignment of 0x80 and a
  writable and executable `INIT` section. HVCI does not accept this layout. A change to the file
  breaks the Microsoft signature. Hantek publishes no compatible driver. The newest vendor
  driver is dated 2025-11-25. WinUSB is a Microsoft inbox driver and HVCI accepts it.
* **Rejected options:** Disable Memory Integrity (the user refused, because it lowers kernel
  protection). Windows 10 virtual machine with USB pass-through (it keeps the vendor software,
  but it adds a second operating system). Linux Mint (it works with libusb, but the user wants
  Windows).
* **Affects:** specifications.md §11 Non-goals, invariants I-01 and I-02, stage 030.

## 20. Python with PyQt6 and pyqtgraph for the GUI

* **Date:** 2026-11-28
* **Decision:** Write the application in Python 3.12. Use PyQt6 for the window and pyqtgraph for
  the waveform plot.
* **Why:** The upstream protocol code is Python (pyusb). PyQt6 is already installed on the PC.
  pyqtgraph draws 4 live channels at a high refresh rate. The user chose this option.
* **Rejected options:** Tkinter with matplotlib (matplotlib redraws are too slow for a live
  display). A C or C++ application on libhantek6xx4 (no C compiler is installed, and the work is
  larger).
* **Affects:** specifications.md §20, stages 060 and 070.

## 30. Base the protocol on libhantek6xx4 and hantek6254bd-mac

* **Date:** 2026-11-28
* **Decision:** Port the USB protocol from hantek6254bd-mac (MIT, Python). Use libhantek6xx4
  (BSD-2-Clause, C) as the second reference. Keep both license notices in the product
  `THIRD_PARTY_NOTICES.md`.
* **Why:** hantek6254bd-mac is the only code known to operate a 6254BD. It needs no vendor DLL
  and no firmware upload. Its transport uses only pyusb, so it can run on Windows.
* **Rejected options:** Reverse engineering of the Hantek DLLs (more work, unclear legal state).
  Calls into `HTHardDll.dll` (it needs the Hantek driver).
* **Affects:** stages 020, 040, 050. Invariant I-05.

## 40. uv manages the product environment

* **Date:** 2026-11-28
* **Decision:** Use uv and a `pyproject.toml` in the product repository. The virtual
  environment lives in `hantek6254\.venv` and is not committed.
* **Why:** uv is installed. It gives a repeatable environment that does not touch the global
  Python packages.
* **Rejected options:** Global pip install (it mixes with other projects on the PC).
* **Affects:** specifications.md §20, stage 010.

## 50. MIT license for the product

* **Date:** 2026-11-28
* **Decision:** License the product under MIT. `LICENSE` holds the text. The copyright holder is
  Freudenthal.
* **Why:** The user asked for the most open license, "like MIT". The upstream code is MIT and
  BSD-2-Clause. Both licenses require that copies keep their notices. Thus a public-domain
  license (Unlicense, CC0, 0BSD) does not make the adapted code more open. MIT is the most open
  license that agrees with the upstream terms in a simple way.
* **Rejected options:** Unlicense, CC0, 0BSD (the upstream notice terms still apply to the
  adapted code). GPL (less open).
* **Affects:** `LICENSE`, `THIRD_PARTY_NOTICES.md`, `pyproject.toml`, known gap G-04.

## 60. Trigger index from the end address and a measured delay

* **Date:** 2026-11-28
* **Decision:** `trigger_index()` uses the end address minus the post-trigger window (cmd
  `0x10` `after`), the phase byte, and a delay of 27 ticks (rising) or 28 ticks (falling) of the
  125 MHz clock. The index is the first sample at or after the edge (`ceil`). With 2 lanes at
  250 MSa/s, the offset in the group comes from phase bit 0 and bit 3 of end − trigger address.
* **Why:** The trigger address of hantek6254bd-mac is one sample group early or late in some
  captures (stage 090: errors up to 8 samples). Measured on 1600 captures: the end address is
  stable, and the delay does not change with the level or the rate. Result: within 1 sample at
  1.56–250 MSa/s in all lane modes.
* **Rejected options:** A search for the level crossing in the source data near the hardware
  index. On a slow edge, ADC rounding moves the first sample at the level code by half a code,
  1–5 samples at 250 MSa/s to 1 GSa/s. The hardware formula is better.
* **Affects:** `device/scope.py`, `systems/device.md`, known gap G-03.
