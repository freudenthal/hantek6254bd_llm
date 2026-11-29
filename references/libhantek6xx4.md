# libhantek6xx4 — protocol reference

**Role:** notes on the libhantek6xx4 USB protocol for the Hantek 6xx4 series. Read only.
**Cap:** 40 KB.
**Updated:** 2026-11-28 (stage 020)

libhantek6xx4 is an early, incomplete C library. It opens the scope and configures it, but its
buffer readback is a `TODO`. Use it to name the commands and the chips. Use
`hantek6254bd-mac.md` for the tested sequence and values.

## 10. Source, commit, license, file list

* URL: https://github.com/pvachon/libhantek6xx4
* Commit: `8a036d71e1ac4f40683b17b6cb5a2178c510f476` (2023-05-05). hantek6254bd-mac names this
  commit as its source.
* License: BSD-2-Clause, Copyright 2019 Phil Vachon. The text is in the "License" section of
  `README.md`. The repository has no `LICENSE` file.
* Language: C, libusb-1.0. Build: `make`.

| File | Lines | Content |
|---|---|---|
| `hantek.c` | 1660 | Open, start-up, front end, ADC, timebase, trigger, capture. |
| `hantek.h` | 145 | Public API, error codes, enums (time per division, volts per division, coupling, trigger, capture mode). |
| `hantek_usb.h` | 169 | Endpoints, control requests, command IDs, bit fields, chip selects. |
| `hantek_priv.h` | 96 | VID, PID, device and channel structures. |
| `hmcad1511.h` | 24 | HMCAD1511 register addresses. |
| `hantek_flash.c`, `.h` | 48 | Bitstream flash read. |
| `hantek_main.c` | 152 | Test program: open, configure, arm in roll mode, poll status. |
| `hantek_hexdump.c`, `.h` | 56 | Debug hex dump. |

## 20. USB

* VID `0x04B5`, PID `0x6CDE` (`HANTEK_PID_6254BD`). The first match in the device list is used.
* No set configuration. Interface 0 is claimed.
* Bulk OUT endpoint 2. Bulk IN endpoint 6 (`0x86`).
* Timeout: 0 (no timeout) on all transfers.
* `_hantek_check_usb_1`: control IN, `0xB2` (`HT_REQUEST_CHECK_READY`), wValue 0, wIndex 0,
  length 10. Byte 0 = 1 means high speed ("ready"). Bulk OUT commands fail if it is not 1.
* Bulk IN reply size: 512 bytes on high speed, 64 bytes on full speed. A short read is an
  error. The caller copies the first bytes it needs.
* Command framing (`_hantek_bulk_cmd_out`): control OUT `0xB3` (`HT_REQUEST_INITIALIZE`),
  wValue 0, wIndex 0, data `0F 03 03 03 00 00 00 00 00 00`; then the `0xB2` check; then the bulk
  OUT. Same as hantek6254bd-mac.

Control requests:

| bRequest | Name | Direction | wValue | Length | Use |
|---|---|---|---|---|---|
| `0xB3` | `HT_REQUEST_INITIALIZE` | OUT | 0 | 10 | Begin command. |
| `0xB2` | `HT_REQUEST_CHECK_READY` | IN | 0 | 10 | Link speed check. |
| `0xA2` | `HT_REQUEST_GET_INFO` | IN | `0x1580` | 71 (`0x47`) | ID string. |
| `0xA2` | `HT_REQUEST_GET_INFO` | IN | `0x1600` | 1154 | Calibration table (577 words). |
| `0xF1` | `HT_REQUEST_BITSTREAM_FLASH_ACCESS` | IN | `0x1E00` | 64 per read | Bitstream flash read. |

## 30. Start-up sequence

`hantek_open_device(&dev, capture_buffer_len)`. In order:

1. Find the device. `libusb_open`. Claim interface 0.
2. Reset: bulk command `0C 00` (`HT_MSG_INITIALIZE`), one time.
3. FPGA version: `0xB2` check, then bulk IN 512. Version = `rx[1] << 8 | rx[0]`.
4. Wake: 5 SPI commands (cmd `0x08`), no delays:
   * HMCAD1511 (cs 4): reg `0x12` = `0x4777` (LVDS termination); reg `0x33` = `0x0003` (gain
     control).
   * ADF4360-2 PLL (cs 2): `0x30 00 65` (R counter: band select clock /8, reference counter 24);
     `0x0F F1 28` (control latch: prescaler 8/9, normal operation, currents 2.5 mA, output
     −5 dBm, digital lock detect); `0x01 38 12` (N counter latch).
5. ID string: `0xA2`, wValue `0x1580`, length 71.
   * PCB revision: the decimal digits in characters 14–18. Non-digits are skipped.
   * Serial number: characters 20–27 (8 characters).
6. Calibration: `0xA2`, wValue `0x1600`, 1154 bytes. Word 576 must be `0xFBCF`
   (`HT_CALIBRATION_NONZERO_FLAG`). If not, "calibration data is not set".
7. Hardware revision: bulk command `09 00` (`HT_MSG_GET_HW_VERSION`), then bulk IN. Revision =
   first 4 bytes, uint32 in host order.

There is no vendor wake `0xEA` and no `0x15E0` read.

## 40. Register writes

### 41. Command IDs (bulk OUT, bytes 0–1 LE)

| ID | Name | Length | Layout |
|---|---|---|---|
| `0x00`, `0x01`, `0x02`, `0x04` | `HT_MSG_POSITION_CH0..CH3` | 4 | `id 00 | dac LE16` |
| `0x03` | `HT_MSG_SEND_START_CAPTURE` | 4 | `03 00 mode 00` |
| `0x05` | `HT_MSG_READBACK_BUFFER` | 4 | `05 00 | (capture_buffer_len >> 1) LE16` |
| `0x06` | `HT_MSG_GET_STATUS` | 2 | Reply byte 0 = status. |
| `0x07` | `HT_MSG_SET_TRIGGER_LEVEL` | 26 | See §44. |
| `0x08` | `HT_MSG_SEND_SPI` | 8 | `08 00 | 4 SPI bytes | cs LE16` |
| `0x09` | `HT_MSG_GET_HW_VERSION` | 2 | Reply: uint32. |
| `0x0A`, `0x0B` | missing | — | Not known to this library. |
| `0x0C` | `HT_MSG_INITIALIZE` | 2 | Reset. |
| `0x0D` | `HT_MSG_BUFFER_STATUS` | 2 | Reply: 5 bytes. |
| `0x0E` | `HT_MSG_BUFFER_PREPARE_TRANSFER` | 4 | `0E 00` + 2 bytes (not filled in this code). |
| `0x0F` | `HT_MSG_SET_TIME_DIVISION` | 6 | `0F 00 | (spacing - 1) LE32` |
| `0x10` | `HT_MSG_SET_TRIG_HORIZ_POS` | 14 | `10 00 | leading LE48 | trailing LE48` |
| `0x11` | `HT_MSG_CONFIGURE_TRIGGER` | 6 | `11 00 mode slope coupling 00` |
| `0x12` | `HT_MSG_SET_TRIGGER_SOURCE` | 6 | See §44. |
| `0x13` | `HT_MSG_SET_SPECIAL_TRIGGER` | — | Pulse or video trigger. Not used. |

SPI byte order: byte 5 is clocked out first, MSB first, then byte 4, then byte 3. For the
HMCAD1511: byte 3 = value low, byte 4 = value high, byte 5 = register. Chip selects:
`0x1` front-end shift register, `0x2` ADF4360-2, `0x4` HMCAD1511.

### 42. Front end

Channel byte bits: 7 bandwidth limit, 6 range > 1 V, 5 range ≤ 1 V, 4 range > 100 mV, 3 range
≤ 100 mV, 2 DC coupling, 1 always 1. Two writes to cs 1 (bytes 2–5 = CH1–CH4): byte 6 = 1,
byte 7 = 0, sleep 4 ms; then the bytes masked to bits 7, 2, 1 and byte 7 = 1, sleep 50 ms. The
comments say: "This is what the SDK does" and "This seems to force latching". Same as
hantek6254bd-mac.

Channel position: `_hantek_set_frontend_level(ch, level)`, `level` 0–255:

```
line   = cal[ch*144]
offset = 60 (2 mV..100 mV), 96 (200 mV..1 V), 132 (2 V..10 V)
mode   = 0 (1 channel), 2 (2 channels), 4 (4 channels)
hi, lo = line[offset + mode], line[offset + mode + 1]
v      = round((hi + lo) / 2)
q      = round((lo - v) / scale[vpd])      scale = 50,20,10,5,2,1,5,2,1,5,2,1
dac    = (upper - lower) / 255 * level + lower,  upper = v + q, lower = v - q
```

Sleep 10 ms after the write. Note: if `lo < v`, then `x` is negative and the cast of `x + 0.5`
to unsigned is undefined in C. Thus the code expects `lo >= hi`. ASSUMPTION: the pair order in
the table is (smaller, larger). Not checked on our scope.

### 43. ADC (HMCAD1511) and timebase

* Full scale `0x55`: 1 channel 25, 2 channels 48, 3–4 channels 63. On PCB revision 105: 0, 10,
  55.
* Input select: map value of channel `i` = `0x2 << i` (CH1 = `0x02` … CH4 = `0x10`).
  1 channel: all 4 ADC inputs. 2 channels: two each. 4 channels: one each.
  `0x3A` = `map[2] << 8 | map[3]`. `0x3B` = `map[0] << 8 | map[1]`.
* Channel count `0x31`: power down (`0x0F` = `0x0200`), then `clk_div << 8 | mask`
  (1 ch: 0, `0x1`; 2 ch: 1, `0x2`; 4 ch: 2, `0x4`), then power up (`0x0F` = 0).
* Coarse gain: 1 ch: `0x2B` = `gain << 8`. 2 ch: `0x2B` = `g0 | g1 << 4`. 4 ch: `0x2A` = `g_i << 4i`.
  Gain codes per range: `0xD, 0xA, 0x7, 0x5, 0x2, 0x0, 0x5, 0x2, 0x0, 0x5, 0x2, 0x0`.
* 3 ms sleep after each HMCAD1511 write.
* Timebase cmd `0x0F`: sample spacing in clock ticks, minus 1. Table by time per division:
  1 for 2 ns–2.5 µs, then 2, 5, 10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000, 25000,
  50000, 100000, 250000, 500000 for 5 µs … 1 s.

### 44. Trigger

* Horizontal position cmd `0x10`: fixed `leading = 0x831C4`, `trailing = 0x7D7D0`, 6 bytes
  each, LE. Comment: "FIXME: hardcoded for experimentation".
* Source cmd `0x12`: byte 2 = `(peak << 6) | (channel_mask << 2) | m`; `m` = 3 (1 ch), 2 (2 ch),
  1 (3–4 ch). Byte 4 = 0. Byte 5 = `(not_enabled << 2) | channel`. Comment: valid only for
  250 MSa/s and lower.
* Level cmd `0x07`, 26 bytes: `pos = round(200 * level / 256) + 28`; `high = pos + slop`,
  `low = pos - slop`, clamp to `0..0xE4`; if invalid, `low = 0x40`. Bytes 2–17 =
  `[high, high, low, low] * 4`. Bytes 18–25 = `pos`.
* Mode cmd `0x11`: mode (0 edge, 1 pulse, 2 video, `0x80` force), slope (0 rise, 1 fall),
  coupling (0 DC, 1 AC).

## 50. Acquisition

* Start cmd `0x03`: `03 00 mode 00`. Capture mode enum: `0` auto, `1` roll, `2` single.
* Status cmd `0x06`: bit 0 triggered, bit 1 data ready, bit 3 pack state, bit 4 SDRAM init.
* Buffer status cmd `0x0D`: 5 reply bytes, read as one LE 40-bit value.
* Readback: cmd `0x0E` (prepare), then cmd `0x05` with `capture_buffer_len / 2`. The bulk read
  of the data is a `TODO`. The library gives no frame format.
* `capture_buffer_len` is 1 to 65536. The test program uses 4096.

## 60. Calibration table

* 577 uint16 words (`HT_CALIBRATION_INFO_ENTRIES = 12*12*4 + 1`). Word 576 = `0xFBCF`.
* Per channel: 144 words at `ch * 144`. Only the blocks at 60, 96, and 132 are used, with the
  `mode` offset 0, 2, or 4 (§42).
* Same use as hantek6254bd-mac for the midpoint. libhantek6xx4 also scales the DAC span with
  `q` to set a position.

## 70. Firmware and FPGA bitstream

No upload. Evidence:

* `hantek_open_device` sends no firmware and no bitstream. It goes straight to the reset
  command.
* The only bitstream code is `hantek_read_bitstream_flash`: control IN `0xF1`, wValue `0x1E00`,
  wIndex 0, 64 bytes per read, `0x80000` bytes (512 KiB) in total. It reads the flash that holds
  the FPGA bitstream. The test program uses it only to dump the flash to a file.
* There is no write path for the flash.

Our own evidence: on 2026-11-28, Windows listed the scope as `USB\VID_04B5&PID_6CDE` while its
driver was blocked. Thus the scope enumerates with its final ID before any host software runs.

## 80. Differences from hantek6254bd-mac, and open points

| Item | libhantek6xx4 | hantek6254bd-mac | Use |
|---|---|---|---|
| Vendor wake `0xEA` | Not sent | Sent first; STALL ignored | mac |
| Reset `0x0C` | 1 time | 3 times | mac |
| `0x15E0` read | No | Yes, 8 bytes | mac |
| Wake SPI delays | None | 2, 2, 2, 15, 0 ms | mac |
| Timeouts | Infinite | 1000 ms | mac |
| ADC mux code | `0x2 << ch` (CH1 = `0x02`) | `16 >> ch` (CH1 = `0x10`) | mac. Comment says this is the 6254BD PCB order. |
| `0x3A`/`0x3B` byte order | `0x3A` = `map2<<8 | map3` | `0x3A` = `mux0 | mux1<<8` | mac |
| Power down around `0x31` | `0x0F` = `0x0200`, then 0 | `0x0F` = 0 only | libhantek6xx4 since stage 107. Measured: without it the 2-input mode starts in one of two states (branch errors ×1 or ×1.2). The power-down clears `0x33` and `0x55`: write them after it. |
| Trigger level | Scaled `pos`, `+28`, max `0xE4` | ADC code direct, ±3 | mac. Verified by the mac trigger checks. |
| Capture flags `0x03` | Enum: 1 roll, 2 single | Bits: 0 auto, 1 roll | mac. Tested. |
| Horizontal window `0x10` | Fixed | Computed from depth and rate | mac |
| Position | Span scaled by `q` | Midpoint only | mac for now. libhantek6xx4 gives a way to move the hardware offset later. |
| Readback | `TODO` | Complete (§52 of mac file) | mac |
| Cmds `0x0B`, `0x1E` | Unknown | Sent at init | mac |

Open points:

* Commands `0x0B`, `0x1E`, and request `0x15E0` have no known meaning.
* The `0x09` hardware revision and the FPGA version are not read by the mac code. They can help
  diagnostics in stage 040.
* PCB revision 105 uses other full-scale values. Stage 030 result: our ID string has `V1.00` at
  characters 14–18 (revision 100), but characters 20–27 hold `D1.00.M0`, not a serial. The
  layout in §30 is not fully correct for our unit. See `specifications.md` §41.
