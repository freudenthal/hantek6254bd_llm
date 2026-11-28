# hantek6254 — system: USB transport

**Updated:** 2026-11-28 (stage 040)
**Cap:** 40 KB.

## Files

* `hantek6254/src/hantek6254/usb/transport.py` — class `Transport`, error classes, protocol
  constants, `spi_packet()`, `default_backend()`.
* `hantek6254/src/hantek6254/usb/__init__.py` — exports `Transport` and the error classes.
* `hantek6254/tests/fake_usb.py` — fake pyusb device for the tests.
* `hantek6254/tests/test_transport.py` — unit tests.
* `.llm/instruments/transportcheck/transportcheck.py` — hardware check.

## Responsibility

Open the scope through WinUSB and libusb. Run the start-up sequence. Give framed bulk commands,
bulk reads, and control transfers to the layers above. Read the raw calibration table. It does
not set channels, timebase, or trigger (stage 050), and does not decode calibration (stage 060).

## Inputs and outputs

* `Transport(backend=None, finder=None, sleep=time.sleep, timeout_ms=1000)`. The defaults use
  `libusb_package.get_libusb1_backend()` and `usb.core.find`. Tests pass a fake finder.
* `open()`: find VID `04B5` PID `6CDE`, set configuration 1 only if it is not active, claim
  interface 0, then `startup()`. On failure it releases the device. Context manager too.
* `startup()`: `vendor_wake()` (0xEA, STALL accepted), reset `0C 00` × 3 (framed), `ping()`, bulk
  read 512 → `reset_reply`, 0xA2/0x1580 → `id_string` (71 bytes), `begin_command()`,
  0xA2/0x15E0 → `unknown_info` (8 bytes), `wake()` (5 SPI writes with delays).
* `bulk_write(cmd)`: 0xB3 begin command, 0xB2 ping, bulk OUT 0x02. Checks the written count.
* `bulk_read(size=512)`, `ctrl_out(req, value, index, data)`, `ctrl_in(req, value, index, n)`.
* `spi_write(chip, register, value)`: bulk command `08 00 00 <value LE16> <reg> <chip> 00`.
* `read_calibration()`: 0xA2/0x1600, returns 1154 raw bytes. Raises if the reply is short.
* `fpga_version`: bytes 0–1 LE of `reset_reply` (libhantek6xx4 meaning).
* Errors, all subclasses of `TransportError`:
  * `DeviceNotFound` — the finder gives nothing, or libusb code `-4` (disconnect).
  * `DeviceAccessError` — claim fails, or libusb code `-3`, `-6`, `-12`. The text names Zadig.
  * `LinkSpeedError` — ping byte 0 is not 1, or the reply is empty.
  * Other USB errors become a plain `TransportError`.

Note: a scope with no WinUSB driver is not listed by libusb (stage 030), so the usual error for
a missing driver is `DeviceNotFound`. Its text also names Zadig.

## Depends on

* pyusb 1.3.1, libusb-package 1.0.30.1 (`libusb-1.0.dll` from the package, not from PATH).
* WinUSB bound to the scope (stage 030).
* Protocol: `.llm/references/hantek6254bd-mac.md` §20, §30, §60.
