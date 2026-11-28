# Stage 040 — USB transport

**Status:** NOT STARTED
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `projects/hantek6254/specifications.md` — §20, §41.
* `projects/hantek6254/invariants.md` — all.
* `projects/hantek6254/decisions.md` — §30.
* `.llm/references/hantek6254bd-mac.md` — §20 USB, §30 Start-up sequence, §60 Calibration table.
* `.llm/references/libhantek6xx4.md` — §30 Start-up sequence, §80 Differences.

## Objective

Write the product USB transport. It opens the scope through WinUSB and libusb, runs the start-up
sequence, and reads the calibration table. Unit tests use a fake USB device.

## Not in this stage

* No channel, timebase, or trigger settings. No acquisition. Stage 050 does those.
* No GUI.
* No decode of the calibration table into gains and offsets. Stage 060 does that. This stage
  returns the raw bytes.

## Deliverables

Product files (5):

* `src/hantek6254/usb/__init__.py`
* `src/hantek6254/usb/transport.py` — class `Transport`: `open()`, `close()`, context manager,
  `ctrl_out()`, `ctrl_in()`, `bulk_write()`, `bulk_read()`, `wake()`, `ping()`,
  `read_calibration()`. Errors: `DeviceNotFound`, `DeviceAccessError` (driver is not WinUSB, or
  the device is busy), `LinkSpeedError`.
* `tests/fake_usb.py` — a fake pyusb device that records every transfer and plays back scripted
  replies.
* `tests/test_transport.py`
* `THIRD_PARTY_NOTICES.md` — add the names of the ported files.

`.llm` files: `systems.md`, `systems/usb-transport.md`, `testing.md`, `measurements.md`,
`todo.md`, this file.

## Initial plan

1. Port the transport from the hantek6254bd-mac reference. Inject the pyusb backend and the
   device finder, so tests can pass the fake device.
2. Get the backend from `libusb_package.get_libusb1_backend()`.
3. Map libusb errors to the three product errors. The `DeviceAccessError` text tells the user to
   bind WinUSB with Zadig.
4. Put an `ASSUMPTION:` comment on each protocol value that stage 030 did not verify (I-06).
5. Write the tests: start-up order matches the reference, a missing device raises
   `DeviceNotFound`, an access error raises `DeviceAccessError`, `read_calibration()` asks for
   1154 bytes and returns them.
6. Hardware check: open the scope, run the start-up, read the calibration two times. Compare the
   two reads. Measure the time from `open()` to the end of the start-up. Save the calibration
   bytes to `.llm/scratch/stage-040/`.
7. Run the verification command. Record the count and the runtime.

## Acceptance criteria

* [ ] `Transport` opens the scope through libusb-package with no other DLL on the PATH.
* [ ] The unit tests prove the start-up order against the reference.
* [ ] The unit tests prove the three error types.
* [ ] The verification command passes with the scope unplugged (I-03).
* [ ] Hardware check: two calibration reads give the same 1154 bytes.
* [ ] `measurements.md` records the start-up time and the hardware check result.
* [ ] `systems.md` and `systems/usb-transport.md` describe the transport.
* [ ] The product commit and the `.llm` commit both start with `stage-040:`.

## New corrections

## Run log

## Mandatory actions for the next run

* Follow the Boot protocol in `.llm/readme.md`. Start at step 1 of the Initial plan.
* Stage 030 must be `COMPLETE` first. The hardware check needs WinUSB.

## Optional fixes

## Open questions
