# Stage 040 — USB transport

**Status:** COMPLETE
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

* [x] `Transport` opens the scope through libusb-package with no other DLL on the PATH.
* [x] The unit tests prove the start-up order against the reference.
* [x] The unit tests prove the three error types.
* [x] The verification command passes with the scope unplugged (I-03).
* [x] Hardware check: two calibration reads give the same 1154 bytes.
* [x] `measurements.md` records the start-up time and the hardware check result.
* [x] `systems.md` and `systems/usb-transport.md` describe the transport.
* [x] The product commit and the `.llm` commit both start with `stage-040:`.

## New corrections

## Run log

### 2026-11-28 — run 1

* Baseline: `uv run pytest -q`: 3 passed. WinUSB bound (stage 030 COMPLETE).
* Step 1: cloned hantek6254bd-mac at `f5476978` to `scratch/stage-040/` and read
  `usb_transport.py`. Ported it to `src/hantek6254/usb/transport.py`. Backend, finder, and sleep
  are injected. Deviation: the plan named one `wake()`; upstream `wake()` is the SPI writes, so
  the 0xEA request is `vendor_wake()` and `wake()` keeps the upstream meaning. Added
  `begin_command()`, `spi_write()`, `startup()`, `fpga_version`, and the kept replies
  `id_string`, `reset_reply`, `unknown_info`.
* Steps 2–3: backend from `libusb_package`. Error map: no device or libusb `-4` →
  `DeviceNotFound`; claim failure, `NotImplementedError`, or `-3`/`-6`/`-12` →
  `DeviceAccessError`; ping byte 0 ≠ 1 or empty → `LinkSpeedError`; other → `TransportError`.
  `DeviceNotFound` names Zadig too, because libusb does not list a scope without WinUSB.
* Step 4: `ASSUMPTION:` comments on the SPI wake values and on the 3 resets (libhantek6xx4 sends
  1). Stage 030 or this stage verified the other values on this scope.
* Step 5: `tests/fake_usb.py` and `tests/test_transport.py` (21 tests). The fake gives
  `usb.util` a `_ctx` with `managed_claim_interface` and `dispose`.
* Step 6: deviation: the check is a new instrument, `instruments/transportcheck/`, so later
  stages can run it again. PASS. Open and start-up 42.6 ms. 3 calibration reads equal (one after
  close and reopen). Signature `0xFBCF`. DLL: `libusb_package\libusb-1.0.dll` in `.venv`. Output
  goes to `scratch/transportcheck/` (instrument output), not `scratch/stage-040/`.
* Step 7: 24 passed in 0.49 s, 0.98 s wall time. I-03: the scope was not unplugged. Instead the
  suite ran with `usb.core.find` replaced by a function that raises: 24 passed. So no test uses
  real USB. I-01 grep: no match.
* Product commit `633d23c`. Scratch `stage-040/` deleted.

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

## Open questions

* Is `0xE005` the FPGA version? The whole 512-byte reply repeats `05 E0`. Stage 050 can
  compare the reply after other commands.
