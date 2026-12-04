# hantek6254

**Role:** what the project is and why it exists. Stable. Rarely changes.
**Cap:** 40 KB.
**Updated:** 2026-12-03 (stage 220)

## 10. What the project is

An open-source Windows application that operates the Hantek 6254BD USB oscilloscope. The
application has a GUI. It does not use the Hantek kernel driver or the Hantek DLLs.

The application talks to the scope through libusb and the Microsoft WinUSB driver. The USB
protocol comes from two open-source projects: libhantek6xx4 (BSD-2-Clause) and
hantek6254bd-mac (MIT). See `decisions.md` §30.

## 20. Who it is for and what they do with it

The user is one engineer with one Hantek 6254BD on one Windows 11 Pro PC. The user does these
tasks:

* Connect the scope and see live waveforms on up to 4 channels.
* Set the volts per division, the coupling, the timebase, and the trigger.
* Read basic measurements: peak-to-peak, mean, RMS, and frequency.
* Save a capture to CSV. Save a raw capture and replay it later.

## 30. Design principles

* Keep Windows Memory Integrity (HVCI) on. Never require a driver that HVCI blocks.
* Keep the USB code apart from the GUI. The GUI must work with a simulated device.
* Make all tests run without hardware. Use a separate, manual check for the real scope.
* Mark every protocol value that is not verified on this scope with `ASSUMPTION:`.
* Prefer small, readable Python over speed. Optimize only after a measurement shows a need.

## 40. Constraints

* Windows 11 Pro, x64, build 10.0.26200. Memory Integrity is on and stays on.
* Python 3.12. PyQt6 and pyqtgraph for the GUI. pyusb and libusb for USB.
* The scope enumerates as USB VID `04B5`, PID `6CDE`. It needs a USB 2.0 high-speed link.
* The scope uses the WinUSB driver (Zadig, one time for each USB port). The user removed the
  Hantek driver packages from the driver store on 2026-11-28 (`specifications.md` §43).
* All measurements are of one 6254BD unit. Gain, offset, interleave, time base, trigger, and
  AC coupling are verified on it (stages 100–200). The input bandwidth is not (G-07). The
  volts reference is one FNIRSI 2C53T meter, not checked against an outside reference
  (G-24).
