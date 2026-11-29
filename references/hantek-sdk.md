# Hantek SDK — calibration use in the vendor DLL

**Source:** `hanteksdk/` in the workspace (the Hantek 6000 SDK, also in
`Hantek-6000_Ver2.2.7_D20220325/SDK/`). `Dll/x86/HTHardDll.dll` (PE32, image base `0x10000000`)
and `Manual/SDK_HTHardDLL-EN.pdf`. Read on 2026-11-28 (stage 105) from the exports and the x86
code, for interoperability. The product does not load the DLL (invariant I-01).
**Status:** read only. Values marked "measured" were checked on the scope (stages 105–107).

## 10. Per-device block

The DLL keeps one block of 1872 bytes for each device (base `0x10015394`):

| Offset | Content | EEPROM read (control IN `0xA2`, wValue) |
|---|---|---|
| `0x00` | Hardware information, 71 bytes (`dsoGetHardInfo`) | `0x1580` |
| `0x0E` | PCB version: 6 characters, `0xFF` skipped, read as a decimal number from the end | (part of `0x1580`) |
| `0x60` | Main calibration, 577 words, signature `0xFBCF` | `0x1600` |
| `0x4E2` | Amplitude calibration, 289 words, signature `0xFACF` | `0x1B00` |

Other EEPROM areas: `0x15E0` = signal generator (DDS) calibration (`dsoGetDDSCali`), `0x1D80` =
ADC calibration (`dsoHTRDADCCali`, read on request, the DLL does not use it itself).

On our scope: the PCB string is `V1.00` → version 0 (default board). `0x1D80` is all `0xFF`.

## 20. Amplitude table (`0x1B00`)

* 289 little-endian uint16 words. Word 288 = `0xFACF`. If the signature is bad, the DLL uses
  1024 for all words. A word more than 180 from 1024 becomes 1024.
* Index `(channel × 12 + range) × 6 + mode`. Mode 0, 1, 2 = 1, 2, 4 ADC inputs. Words 3–5 of an
  entry are not used. Unit: 1/1024.
* Range entry used: range index 0–5 → 5, 6–8 → 7, 9–11 → 9 (`dsoHTSetAmpCalibrate` code at
  `0x100024f0`, table at `0x10002818`).
* Our scope (CH1–CH4, entries 5, 7, 9, modes 1/2/4 inputs): CH1 1166/1094/1032, 1145/1076/1059,
  1119/1047/1031; CH2 1145/1094/1025, 1126/1071/1042, 1100/1047/1022; CH3 1152/1083/1020,
  1119/1059/1039, 1106/1041/1015; CH4 1166/1094/1030, 1145/1070/1053, 1119/1049/1031. All other
  words 1024.

## 30. cmd `0x1E` (26 bytes)

`1E 00`, 4 × uint16 gain, 4 × uint32 offset (LE). For each stream k:

```
offset[k] = int((1 - gain[k] / 1024) * pos'[k] * 1024 + 0.5), 25-bit two's complement
pos'[k]   = int((pos[k] - 128) * 0.78125 + 128.5)      pos = channel position 0..255
```

Offset is 0 when the gain is 1024. The DLL picks the gains by mode: 4 ADC inputs: stream i =
channel i. 1 and 2 ADC inputs: the value of the first enabled channel in all 4 streams.

Measured (stage 105): the FPGA multiplies each data stream by gain/1024 and adds offset/1024,
then truncates. Without an extra half code (+512) in the offset, codes near the zero move down
by up to 1. Stream k: 4 ADC inputs = lane k; 2 ADC inputs = streams 0, 1 for the first input,
2, 3 for the second; 1 ADC input = all 4 streams, interleaved samples (a gain on one stream
changes the amplitude by 1/4).

Measured (stage 106): the multiply acts on the 8-bit codes. An output code changes only when
(gain/1024 − 1) × (code − zero) passes half a code, so a gain within about 0.8 % of 1024
changes nothing at an amplitude of 100 codes (1025–1028: no change; 1032: +1 code). An offset
DAC dither does not help: the input steps are whole codes. Sample phases (index mod 8) of each
stream: 1 ADC input stream k = {2k, 2k+1}; 2 ADC inputs stream 0 = {0, 1, 4, 5}, stream 1 =
{2, 3, 6, 7} (streams 2, 3 the same for the second input). A gain of +17 % on one stream at
500 MSa/s or 1 GSa/s makes about half of the rising-edge triggers start on a falling edge;
gains within 3 % of each other did not (0 of 12).

## 40. ADC mode and full scale

* Channel mode from `(channel set, time base)` (code at `0x10001900`): 3–4 channels → 4 inputs;
  2 channels → 2 inputs at time base index ≤ 7, else 4; 1 channel → 1 input at index ≤ 6, 2 at
  index 7, else 4. That is, 1 input only at 1 GSa/s and 2 inputs only at 500 MSa/s. The product
  does the same (`adc_inputs = min(4, 8 // multiplier)`).
* Measured (stage 106): `0x55` is a smooth full scale control. One code up lowers the gain
  by 0.23–0.26 % (1 GSa/s: code 0 +0.4 %, code 63 −14.4 % against 25 MSa/s on CH1). It acts
  before the 8-bit codes.
* Measured (stage 106): fine gain registers `0x34`–`0x37`, two 7-bit two's complement codes
  each (low byte, high byte), one per branch 1–8. +63 ≈ +0.85 %, −64 ≈ −0.77 %, about
  0.012 % per step. Register `0x33` = 3 (start-up) enables them. Branch → sample phase
  (index mod 8): 1 ADC input: 1→0, 2→2, 3→5, 4→7, 5→3, 6→1, 7→6, 8→4. 2 ADC inputs: 1→{0, 4},
  2→{2, 6}, 3→{1, 5}, 4→{3, 7} for the first input; 5–8 the same for the second.
* Measured (stage 107): 4 ADC inputs: input k (1–4) = branches 2k−1 (even samples at
  250 MSa/s) and 2k (odd samples). At 125 MSa/s and less the record holds only branch 2k−1.
  The ADC power-down (`0x0F` = `0x0200`) clears `0x33` (fine gains then have no effect) and
  `0x55`.
* `dsoHTADCCHModGain` writes HMCAD1511 `0x55` for the mode. PCB version 0 (default): 25, 48,
  63 for 1, 2, 4 inputs. PCB 105: 0, 10, 55. PCB 106: code = clamp(trunc(32.5 + 333.33 ×
  (1 − x)), 0, 63) with x = 1.1, 1.08, 0.95.

## 50. Position (`dsoHTSetCHPos`)

The DLL sets the position with the offset DAC from the main table (see libhantek6xx4 §42). The
main table has data only in the blocks for 100 mV, 1 V, and 10 V. Measured (stage 105): the
code changes by 0.77–0.84 × (255 / pair span × range ratio) for one DAC step.
