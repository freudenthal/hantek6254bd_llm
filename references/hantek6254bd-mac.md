# hantek6254bd-mac — protocol reference

**Role:** notes on the hantek6254bd-mac USB protocol for the 6254BD. Read only.
**Cap:** 40 KB.
**Updated:** 2026-11-28 (stage 020)

All values in this file come from the upstream code at the commit below. They are tested by the
upstream author on one 6254BD on macOS. They are not tested on our scope. Product code that uses
a value from this file must mark it `ASSUMPTION:` until a hardware check confirms it (I-06).

## 10. Source, commit, license, file list

* URL: https://github.com/ftjn740/hantek6254bd-mac
* Commit: `f5476978b003fc082078b72438d61d612e4c974b` (2026-11-26). 6 commits in the history.
* License: MIT, Copyright (c) 2026 Michael Rong. The upstream `THIRD_PARTY_NOTICES.md` says that
  `usb_transport.py` and `bench_driver.py` adapt libhantek6xx4 commit `8a036d7` (BSD-2-Clause).
  It also names pyhantek (danielkucera) and hantek6004 (hackhantek) as consulted sources.
* Language: Python, pyusb, Tk GUI.

| File | Lines | Content |
|---|---|---|
| `usb_transport.py` | 90 | `ScopeUSB`: open, start-up, command framing, ping, wake, calibration read. |
| `bench_driver.py` | 212 | `BenchDriver(ScopeUSB)`: front end, ADC routing, sample rate, trigger, capture, readout. |
| `scope.py` | 1262 | Tk GUI. Acquisition loop in `tick()` and `acquire()` (lines 833–945). |
| `waveform.py` | 160 | `Waveform` record, `.hk6254` file save and load, block average, CSV export. |
| `instrument_setup.py` | 100 | Setup file validation, list of manual sample rates. |
| `usb_check.py` | 5 | Sends GET_CONFIGURATION. |
| `verify_acquisition.py`, `verify_hardware_trigger.py` | 361 | Hardware acceptance checks with the SAMPLE output on CH1 and CH2. |
| `test_*.py` | 313 | Unit tests for the GUI logic. |

## 20. USB

* VID `0x04B5`, PID `0x6CDE`. Found with `usb.core.find`.
* Configuration 1. The code calls `set_configuration(1)` only if the active configuration is not
  1. Interface 0 is claimed.
* Bulk OUT endpoint `0x02`. Bulk IN endpoint `0x86`.
* Timeout: 1000 ms for all transfers.
* Link speed check, "ping": control IN, bmRequestType `0xC0`, bRequest `0xB2`, wValue 0, wIndex 0,
  length 10. Byte 0 must be `0x01`. Any other value means that the link is not high speed. The
  code raises "The 6254BD requires a USB high-speed link".
* Command framing. Every bulk OUT command (`bwrite`) is three transfers:
  1. Control OUT `0x40`, bRequest `0xB3`, wValue 0, wIndex 0, data
     `0F 03 03 03 00 00 00 00 00 00` (10 bytes). This is "begin command".
  2. Ping (`0xB2`, as above).
  3. Bulk OUT to `0x02` with the command bytes. The written count must equal the length.
* Replies to commands are bulk IN reads of 512 bytes from `0x86`. Only the first bytes are used.
* Command bytes 0–1 are the command ID, little endian. In this file, `cmd 0xNN` names a command.

## 30. Start-up sequence

`ScopeUSB.__init__`, then `BenchDriver.__init__`. In order:

| # | Transfer | Type | Req | wValue | wIndex | Len / data | Notes |
|---|---|---|---|---|---|---|---|
| 1 | find, configure | — | — | — | — | — | Set configuration 1 if needed. Claim interface 0. |
| 2 | Vendor wake | `0x40` | `0xEA` | 0 | 0 | 10 zero bytes | A STALL (errno 32, libusb `-9` PIPE) is ignored. Comment: "expects a vendor wake before its FPGA reset". |
| 3 | cmd `0x0C` ×3 | bwrite | — | — | — | `0C 00` | FPGA reset. Sent three times. Each is begin + ping + bulk. |
| 4 | Ping | `0xC0` | `0xB2` | 0 | 0 | 10 | Byte 0 = 1. |
| 5 | Bulk IN | `0x86` | — | — | — | 512 | Reply to the reset. libhantek6xx4 reads the FPGA version from bytes 0–1 (LE) here. This code discards it. |
| 6 | Info string | `0xC0` | `0xA2` | `0x1580` | 0 | 71 | ID string. Discarded here. See libhantek6xx4 §30 for the layout. |
| 7 | Begin command | `0x40` | `0xB3` | 0 | 0 | `0F 03 03 03` + 6 zero | Then a ping. No bulk write follows. |
| 8 | Read | `0xC0` | `0xA2` | `0x15E0` | 0 | 8 | Purpose unknown. Discarded. Not in libhantek6xx4. |
| 9 | `wake()` | bwrite ×5 | — | — | — | 8 bytes each | SPI writes. See below. |
| 10 | Calibration | `0xC0` | `0xA2` | `0x1600` | 0 | 1154 | See §60. Length must be 1154. Last word must be `0xFBCF`. |
| 11 | `initialize_frontend()` | bwrite | — | — | — | — | See §40.6. |

If a step fails, the code calls `usb.util.dispose_resources` and raises.

`wake()` SPI writes. Packet: `struct.pack("<BBBHBBB", 8, 0, 0, value, address, chip, 0)`.

| Chip | Address | Value | Delay after | Meaning (from libhantek6xx4) |
|---|---|---|---|---|
| 4 | `0x12` | `0x4777` | 2 ms | HMCAD1511 LVDS termination |
| 4 | `0x33` | `0x0003` | 2 ms | HMCAD1511 gain control |
| 2 | `0x30` | `0x0065` | 2 ms | ADF4360 PLL, R counter latch |
| 2 | `0x0F` | `0xF128` | 15 ms | ADF4360 PLL, control latch |
| 2 | `0x01` | `0x3812` | 0 | ADF4360 PLL, N counter latch |

## 40. Register writes

### 41. SPI write, cmd `0x08`

8 bytes: `08 00 | b2 b3 b4 b5 | cs 00`. For a chip register write:
`struct.pack("<BBBHBBB", 8, 0, 0, value, register, chip, 0)`. Thus byte 3 = value low, byte 4 =
value high, byte 5 = register, byte 6 = chip select.

Chip selects: 1 = front-end shift register, 2 = ADF4360 PLL, 4 = HMCAD1511 ADC.

`adc(register, value)` writes chip 4 and then sleeps 3 ms.

### 42. Front end (relays and coupling), cmd `0x08` with cs 1

One byte per channel. For volts per division `v` and coupling:

```
bits = 2 | (4 if DC else 0) | (32 if v <= 1 else 64) | (8 if v <= 0.1 else 16)
```

Bit 7 is the bandwidth limit. This code never sets it. Two writes:

1. `08 00 b0 b1 b2 b3 01 00`, then sleep 4 ms.
2. `08 00 (b0&0x86) (b1&0x86) (b2&0x86) (b3&0x86) 01 01`, then sleep 50 ms. This latches the
   relays.

Volts per division list (index 0–11): 2, 5, 10, 20, 50, 100, 200, 500 mV, 1, 2, 5, 10 V.

### 43. ADC gain

HMCAD1511 coarse gain code per volts-per-division index: `13, 10, 7, 5, 2, 0, 5, 2, 0, 5, 2, 0`.
The front-end relay group gives the coarse step (≤ 100 mV, ≤ 1 V, > 1 V). The ADC gain gives the
fine step inside the group.

`gain = sum(GAINS[index(ch)] << (4*lane))` over the lane order (§44).

* 4 ADC inputs: register `0x2A` = `gain`.
* 2 ADC inputs: register `0x2B` = `(gain & 0xFF) | ((gain & 0xF) << 8)`.
* 1 ADC input: register `0x2B` = `(gain & 0xF) * 0x111`.

### 44. ADC routing, `route(inputs, order)`

`inputs` is the ADC input count (1, 2, or 4). `order` lists the physical channels per lane.

* Mux code of physical channel `ch`: `16 >> ch`. CH1 = `0x10`, CH2 = `0x08`, CH3 = `0x04`,
  CH4 = `0x02`. Comment: "On the 6254BD PCB the BNC inputs select ADC mux bits 4,3,2,1".
* `mux` = each of the first `inputs` channels, repeated `4 // inputs` times (4 entries).
* Writes, in order:

| Register | Value |
|---|---|
| `0x55` full scale | 4 inputs: 63. 2 inputs: 48. 1 input: 25. |
| `0x3A` input select low | `mux[0] | mux[1] << 8` |
| `0x3B` input select high | `mux[2] | mux[3] << 8` |
| `0x0F` power down | 0 |
| `0x31` channel count and clock divide | 4 inputs: `0x0204`. 2 inputs: `0x0102`. 1 input: `0x0001`. |

Default route (`route_default_adc`): `0x3A`=`0x0810`, `0x3B`=`0x0204`, `0x0F`=0, `0x31`=`0x0204`,
`0x2A`=`0x5550`.

### 45. Channel offset (position), cmds `0x00`, `0x01`, `0x02`, `0x04`

4 bytes: `struct.pack("<BBH", cmd, 0, dac)`. The command for CH1–CH4 is `0, 1, 2, 4`. This code
always sets the DAC to the calibrated midpoint (§60), so code 128 is the centre. The GUI moves
traces on screen only. It does not move the hardware offset.

### 46. Power-on defaults, `initialize_frontend()`

In order:

1. cmd `0x0B`: `struct.pack("<HIH", 0x0B, 100_000_000, 3)`. Not in libhantek6xx4. Purpose
   unknown.
2. ADC `0x55` = 63.
3. cmd `0x10` window: `struct.pack("<BBIHIH", 0x10, 0, 214828, 0, 205600, 0)`.
4. Default route (§44).
5. cmd `0x0F` divider: `struct.pack("<HI", 0x0F, 99)`.
6. cmd `0x10` window again (same bytes as 3).
7. Front end: `08 00 36 36 36 36 01 00`, sleep 4 ms; `08 00 06 06 06 06 01 01`, sleep 50 ms.
8. Default route again.
9. cmd `0x12` source: `12 00 3D 00 00 00`, sent two times.
10. Offsets: cmd 0 = `0x6201`, cmd 1 = `0x7064`, cmd 2 = `0x6980`, cmd 4 = `0x72D9` (fixed values,
    not from calibration).
11. cmd `0x1E`: `struct.pack("<H4H16x", 0x1E, 1024, 1024, 1024, 1024)` (26 bytes). Not in
    libhantek6xx4. Purpose unknown.
12. cmd `0x07` level: `07 00` + `[132, 132, 124, 124] * 4` + `[128] * 8` (26 bytes).
13. cmd `0x11`: `struct.pack("<HHH", 0x11, 0, 0)`.

### 47. Sample rate, cmd `0x0F`

Base clock `CLOCK` = 125 MHz. `sampling_clock(requested, inputs)` returns
`(actual_rate, divider, multiplier)`.

* If `requested <= 125 MHz`: pick the divider `d` that gives the nearest rate from the set
  `{1, 2, 3, a, a-1, a+1}`, `a = round(CLOCK/requested)`. Rate = `CLOCK / d`, but the FPGA treats
  `d = 2` as divide by 2.5. Multiplier = 1.
* Else: divider = 1, multiplier = the value from `{1, 2, 4, 8}` with `multiplier * inputs <= 8`
  nearest to `requested / CLOCK`. Rate = `CLOCK * multiplier`.
* Write: `struct.pack("<BBI", 0x0F, 0, divider - 1)` (6 bytes).
* `adc_inputs = min(4, 8 // multiplier)`. The ADC route uses `adc_inputs`, not the channel count.

Maxima: 1 GSa/s with 1 channel, 500 MSa/s with 2, 250 MSa/s with 3 or 4.
GUI manual rates: 125 k, 250 k, 500 k, 1.25 M, 2.5 M, 5 M, 12.5 M, 25 M, 50 M, 125 M, 250 M,
500 M, 1 G. Auto mode requests `160 / (time per division)`.

### 48. Capture window, cmd `0x10`

14 bytes: `struct.pack("<BBIHIH", 0x10, 0, before, 0, after, 0)`. Values are in 125 MHz ticks.

```
ticks_per_sample = CLOCK / actual_rate
half    = round(depth / 2 * ticks_per_sample)
margin  = round(1024 * ticks_per_sample)
before  = half + margin + 9228
after   = half + (margin if depth * lanes < 65536 else 0)
```

The trigger is at the centre of the record.

### 49. Trigger, cmds `0x12`, `0x11`, `0x07`

Sent when the trigger settings change, before an arm:

* cmd `0x12` source, 6 bytes: `12 00 | (mask << 2) | discard | 00 | interleave | lane`.
  `mask = (1 << lanes) - 1`. `interleave = multiplier.bit_length() - 1`.
  `discard = (8 // lanes).bit_length() - 1 - interleave`. `lane` = the index of the source in the
  enabled channel list.
* cmd `0x11` mode, 6 bytes: `11 00 00 | falling | 00 00`. `falling` = 1 for a falling edge.
* cmd `0x07` level, 26 bytes: `07 00` + `[hi, hi, lo, lo] * 4` + `[center] * 8`.
  `center` = ADC code 0–255. `hi = min(255, center + 3)`. `lo = max(0, center - 3)`.
  `center = 128 + 25 * level_volts / (volts_per_div * probe)`.

## 50. Acquisition

### 51. Lanes and channel modes

* `lanes = 4 if channels >= 3 else channels`. Valid channel sets: any non-empty sorted subset of
  CH1–CH4.
* Lane order = enabled channels, then the other channels. With 3 channels, the 4th lane repeats
  the last enabled channel. The readout drops that lane. (Product since stage 107: the 4th
  lane samples the channel that is not enabled. Measured: with the repeat, CH3 read 1 % high.)
* Memory: 65536 bytes. Depths per channel: 4096, 8192, 16384, 32768, 65536, limited by
  `depth * lanes <= 65536`. Thus 4 lanes: up to 16384. 2 lanes: up to 32768. 1 lane: 65536.

### 52. Arm, wait, read (`capture_edge`)

1. Arm: cmd `0x03`, 4 bytes `03 00 | flags | 00`. Bit 0 = auto timeout (Auto mode). Bit 1 =
   rolling writes; keep it 0 for a frozen single-shot record. Return.
2. Poll on later calls (GUI polls every 10 ms while armed): cmd `0x06` `06 00`, then bulk read
   512. Status = byte 0. Bit 1 = data ready. Bit 0 = triggered. If bit 1 is 0, return and poll
   again. If not triggered and not auto: error.
3. cmd `0x0D` `0D 00`, then bulk read 512. `trigger_addr, end_addr, phase =
   struct.unpack_from("<HHB", reply)`.
4. Start address (16-bit ring):
   * If `depth * lanes == 65536` or not triggered: `start = (end_addr - length) & 0xFFFF`.
   * Else: `start = (trigger_addr - length // 2) & 0xFFFF`.
   * `length = depth * lanes`.
5. Trigger index (sample in the record):
   `coarse = ((trigger_addr - start) & 0xFFFF) // lanes`,
   `index = coarse + (8 // lanes) + (7 - phase) % (8 // lanes) - round(142e-9 * rate)`.
   142 ns is a measured pipeline delay. The index must be in `[0, depth)`.
6. Read (`read_frozen(start)`):
   * cmd `0x0E`: `struct.pack("<BBH", 0x0E, 0, start)`.
   * cmd `0x05`: `05 00 00 | length // 512`. As a LE uint16 this is `length / 2`.
   * Ping.
   * One bulk read of `length` bytes from `0x86`. The count must equal `length`.

### 53. Frame format

* Samples are unsigned 8-bit ADC codes.
* Interleaved by lane: sample `k` of lane `i` is byte `k * lanes + i`. Split with
  `data[i::lanes]`.
* Lane `i` is the `i`-th enabled channel.
* Volts: `(code - 128) * volts_per_div * probe / 25`. 25 codes per division. Code 128 is the
  centre.
* Time of sample `k`: `(k - origin) / rate`. `origin` = trigger index, or `depth // 2` if there
  was no trigger.
* Interleave above 125 MSa/s is done inside the ADC (HMCAD1511). The stream format does not
  change.

### 54. Record file `.hk6254`

JSON, compact. Keys: `version` (1 or 2), `raw` (list of base64 strings, one per channel),
`rate`, `scales`, `probes`, `couplings` (4 entries each), `source`, `slope` ("Rising" or
"Falling"), `level`, `trigger_index` (int or null), `time_div`, `channels` (1-based list).
Optional `averages` and `average`. Version 1: channels are `1..n` and `n != 3`. Limit 8 MB. The
upstream repository has a sample file, `SAMPLE-CH1-CH2.hk6254`.

## 60. Calibration table

* Read: control IN `0xC0`, `0xA2`, wValue `0x1600`, wIndex 0, length 1154.
* Layout: 577 little-endian uint16 (`struct.unpack("<577H")`). Word 576 is the signature
  `0xFBCF`.
* Words 0–575: 4 channels × 144 words. 144 = 12 volts-per-division blocks × 12 words.
* Use: the DAC offset for channel `i` at range `v`:

```
base = i*144 + (60 if v <= 0.1 else 96 if v <= 1 else 132) + {1: 0, 2: 2, 4: 4}[adc_inputs]
dac  = round((cal[base] + cal[base + 1]) / 2)
```

  60, 96, and 132 are the start of the blocks for 100 mV, 1 V, and 10 V. Only those three
  blocks are used. Inside a block, words 0–1, 2–3, and 4–5 are a pair for 1, 2, and 4 ADC
  inputs. Words 6–11 are not used.
* Send `dac` with the position command (§45) after each range or route change.
* The table gives the offset only. It gives no gain correction. Volts use the nominal 25 codes
  per division.

## 70. Firmware and FPGA bitstream

No upload. Evidence:

* `ScopeUSB.__init__` and `BenchDriver.__init__` send only the transfers in §30. No transfer
  carries a firmware or bitstream image.
* The repository holds no firmware or bitstream file.
* The README names only a high-speed USB link as a need.

See libhantek6xx4 §70 for the flash read command.

## 80. Differences and open points

Differences from libhantek6xx4 are in `libhantek6xx4.md` §80. Open points for this source:

* The purpose of control read `0x15E0` (8 bytes), cmd `0x0B`, and cmd `0x1E` is unknown. Copy
  them as they are.
* The vendor wake `0xEA` can STALL. The code ignores errno 32 or backend error `-9`. Stage 030
  result on Windows WinUSB: the wake STALLs with errno 32 and code `-9`. The same check works.
* Stage 030 result: on WinUSB the ping `0xB2` reply is 1 byte. The code reads byte 0 only.
* WinUSB cannot change the configuration. `set_configuration(1)` must be skipped when the active
  configuration is 1 (the code does this).
* Bulk reads of 65536 bytes in one call: not tested on Windows.
* The verify scripts expect the SAMPLE output on CH1 and CH2 to read 0.17–0.24 V peak-to-peak at
  probe factor 1, 980–1020 Hz, duty 45–55 %. Use this for stage 100.
* README: "Absolute gain, analog bandwidth and ADC interleaving accuracy require external
  references." (G-03.)
