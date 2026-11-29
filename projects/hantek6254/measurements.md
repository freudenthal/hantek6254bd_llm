# hantek6254 — measurements

**Role:** recorded numbers. Append only. This is the result store for analysis work.
**Cap:** 40 KB. Shard by stage range when this file passes the cap.
**Updated:** 2026-11-28

| Date | Stage | What was measured | Value | Method |
|---|---|---|---|---|
| 2026-11-28 | 030 | `usbprobe` on WinUSB | PASS, before and after a replug | `.llm/instruments/usbprobe` |
| 2026-11-28 | 040 | `Transport.open()` and start-up time | 42.6 ms | `transportcheck`, `time.perf_counter` |
| 2026-11-28 | 040 | Calibration read time (1154 bytes) | 50.5 ms | `transportcheck` |
| 2026-11-28 | 040 | Calibration reads equal | 3 of 3 equal (2 in one session, 1 after reopen). Signature `0xFBCF`. SHA-256 `5b8e69b5…48dd1` | `transportcheck` |
| 2026-11-28 | 040 | Calibration table content | 144 of 576 words set: words 60–71, 96–107, 132–143 of each channel. The other 432 are `0xFFFF`. Matches references/hantek6254bd-mac.md §60 | `transportcheck`, Python decode |
| 2026-11-28 | 040 | Reset reply bytes 0–1 (FPGA version per libhantek6xx4) | `0xE005`. The 512-byte reply repeats `05 E0` | `transportcheck` |
| 2026-11-28 | 040 | Verification command | 24 passed, 0.49 s test time, 0.98 s wall time | `uv run pytest -q` |
| 2026-11-28 | 050 | `Scope.open()` with front-end init | 395 ms, 407 ms, 297 ms (3 runs) | `capturecheck`, `time.perf_counter` |
| 2026-11-28 | 050 | Auto capture time at 1 MSa/s (arm to frame) | About 45 ms for depths up to 32768; 103 ms for 65536 × 1 channel | `capturecheck` |
| 2026-11-28 | 050 | Auto captures in 1, 2, 3, 4 channel modes | Shape right, second `read_frozen()` gives the same bytes, smallest and largest depth | `capturecheck` |
| 2026-11-28 | 050 | Open input, code mean | 128 at 0.1 V/div and above (sd < 1 code); 132–134 at 10 mV/div; 151–161 at 2 mV/div (sd 2.5–3.0) | `capturecheck` |
| 2026-11-28 | 050 | Probe compensation output, CH1 and CH2, probe ×1, DC | 0 to 2.0 V square wave, 1000 Hz. 2.02 V at 0.5 V/div, 2.00 V at 1 V/div, 2.16 V at 2 V/div (offset about +0.25 V). Clips at code 255 at 0.1 and 0.2 V/div | `scratch` sweep script, auto trigger, 500 kSa/s |
| 2026-11-28 | 050 | Edge trigger on the compensation output, 1 V/div, 500 kSa/s | Frames 2–5: 2.000 V p-p, 999.8–1000.0 Hz, trigger index 2053–2054, 1 sample from the edge. Frame 1 after `open()`: 2.40 V (transient) | `capturecheck --signal --scale 1.0 --pp 1.8 2.2` |
| 2026-11-28 | 050 | Verification command | 74 passed, 0.84 s test time (first cold run 15.6 s). Also 74 passed with `usb.core.find` patched to raise (I-03) | `uv run pytest -q` |
| 2026-11-28 | 060 | Calibration used words unset | 0 of 72 (blocks 60, 96, 132, pair words 0–5, 4 channels) | `voltcheck` |
| 2026-11-28 | 060 | Calibration midpoints (1, 2, 4 ADC inputs, block 96) | CH1 28868 28842 28837; CH2 29346 29326 29311; CH3 28622 28607 28586; CH4 28822 28824 28778. The three blocks differ by 10 or less per pair | `voltcheck` |
| 2026-11-28 | 060 | Compensation output decoded to volts, CH1 and CH2, probe ×1, DC | 0.5 V/div: low 0.000 V, high 2.000 V (CH2 2.020 V), 999.8–1000.0 Hz. 1 V/div: 0.000 V and 2.000 V, 1000.0 Hz. 3 frames each, no clipping | `voltcheck` |
| 2026-11-28 | 060 | `voltcheck --simulated` | PASS: 0.000 V and 2.000 V, 1000.0 Hz | `voltcheck` |
| 2026-11-28 | 060 | Verification command | 100 passed, 0.63 s test time. Also 100 passed with `usb.core.find` patched to raise (I-03) | `uv run pytest -q` |
| 2026-11-28 | 070 | GUI frame rate, simulated device, Run, 4 ch × 4096 at 1 MSa/s | 43 frames in 2.00 s = 21.5 frames/s (cap 30/s, 5 ms poll timer) | `guishot` |
| 2026-11-28 | 070 | GUI render after Single | 4 traces as expected: CH1 0 to 2 div square, CH2 ±1 div sine, CH3 ±0.5 div triangle, CH4 0; rising edge at time 0; x from −2.05 to +2.05 ms | `guishot`, PNG checked by eye |
| 2026-11-28 | 070 | `uv run hantek6254` (offscreen) | Still running after 3 s (no start error) | `timeout 3` |
| 2026-11-28 | 070 | Verification command | 107 passed, 1.29 s test time (GUI tests 1.05 s, 5 runs equal). Also 107 passed with `usb.core.find` patched to raise (I-03) | `uv run pytest -q` |
| 2026-11-28 | 080 | GUI frame rate, simulated device, Run, 4 ch × 4096, 0.5 ms/div | 57 frames in 2.00 s = 28.5 frames/s (was 21.5: `time.monotonic` resolution 15.6 ms; now `perf_counter`) | `guishot` |
| 2026-11-28 | 080 | Scope USB timing, 4 ch × 4096 at 817 kSa/s, poll every 5 ms | arm 0.3 ms; poll without frame 0.5 ms; poll with frame (read 16 KB) 2.2 ms; arm to frame 13.6 ms (median of 20) | scratch script |
| 2026-11-28 | 080 | Scope status polls after arm, in the window | 2 polls without a frame before every frame (88 for 44 frames; 112 for 54). Ready comes at the third poll, not after a fixed time | scratch script |
| 2026-11-28 | 080 | GUI frame rate, real scope, Run, 4 ch × 4096, 0.5 ms/div | 22.0 frames/s with poll after the frame interval; 27.0–28.3 frames/s with poll during the interval | `guilive` step 7 |
| 2026-11-28 | 080 | `guilive` on the scope | CH1 0.00/2.00 div at 1 V/div; 0.00/4.00 div at 0.5 V/div; 0.2 ms/div: 2.016 MSa/s, 1000.1 Hz; falling edge 4.00 → 0.00 div; Normal, level 2.5 V: 0 frames in 1.5 s | `guilive` |
| 2026-11-28 | 080 | Disconnect during Run, then connect (window) | "No device" at once (DeviceNotFound, errno 19, libusb −4). Retries: "not found" ×7, one bulk read timeout during enumeration, then open at 2.3 s after the timeout. Single after reconnect: 0.00/2.00 div | `guilive --replug --events` |
| 2026-11-28 | 080 | Disconnect and connect (Scope only) | DeviceNotFound at the next control transfer. Reopen: "not found" ×8, a bulk read timeout, a "disconnected" error, then open; 30 frames | scratch script |
| 2026-11-28 | 080 | Verification command | 126 passed, 2.58 s test time (3 runs equal). Also 126 passed with `usb.core.find` patched to raise (I-03) | `uv run pytest -q` |
| 2026-11-28 | 090 | Rising-edge intervals of CH1 (1 kHz) in full-memory records, before the fix | 4 ch × 16384 at 3.205 MSa/s: an extra edge at sample 2 (first interval 1779.5, then 3205.1–3205.4). 1 ch × 65536 at 12.5 MSa/s: edge at sample 8. 2 ch × 32768: edge at sample 4. Not full: no extra edge. First 8 bytes of the record = the newest data | scratch script |
| 2026-11-28 | 090 | Full-memory record start and end addresses | end − trigger = 0x8010 (1 ch × 65536); head 8 bytes equal the tail level at 12.5 and 125 MSa/s, 1 and 4 lanes. After start = end + 8: intervals 3205.1–3205.4 (16384 × 4), 12500.5 (65536 × 1), no extra edge | scratch script |
| 2026-11-28 | 090 | Edge crossing (code 153) minus trigger index, 8 captures per case, 0.5 ms/div | 1 ch 32768/65536, 2 ch 16384/32768, 4 ch 8192/16384 at 1.6–12.5 MSa/s: −0.6 to +0.7 samples (the first capture after apply: up to +7.7) | scratch script |
| 2026-11-28 | 090 | The same at 20 µs/div | 1 ch 32768 at 125 MSa/s: −1 or +7/+8; 1 ch 65536 at 250 MSa/s: +6/+7; 2 ch 32768 at 125 MSa/s: −1 or +3/+4; 2 ch 16384 at 50 MSa/s: 0 to +4; 4 ch at 31.25–50 MSa/s: −0.8 to +2.3 | scratch script |
| 2026-11-28 | 090 | `guilive` on the scope, stage 090 steps | Measurements: Vpp 2.040 V, mean 1.003 V, RMS 1.416 V, 1000.0 Hz. Depth 16384 × 4: index 8188, 1000.0 Hz, 28.5 frames/s in Run. Depth 65536 × 1: 12.5 MSa/s, index 32750, 1000.0 Hz. Position +5 div: 408.5 kSa/s, x −5.021 to 5.004 ms. Record 22094 bytes, load equal, CSV 4097 lines | `guilive` |
| 2026-11-28 | 090 | GUI frame rate, simulated device, 0.5 ms/div, with the measurement table | 57 frames in 2.01 s = 28.3 frames/s | `guishot` |
| 2026-11-28 | 090 | Verification command | 180 passed, 4.02–4.49 s test time (4 runs). Also 180 passed with `usb.core.find` patched to raise (I-03) | `uv run pytest -q` |
| 2026-11-28 | 100 | Upstream `SAMPLE-CH1-CH2.hk6254` (commit f547697), loaded with `Record.load()` | 22095 bytes, SHA-256 `cc887bf5…80c42c4a`. Header as `systems/analysis.md`. CH1 Vpp 0.228 V, 999.74 Hz; CH2 Vpp 0.248 V, 999.73 Hz; CH3, CH4 flat. Edge at index 2050–2051. `save()` gives the same bytes | scratch script |
| 2026-11-28 | 100 | Address reply (cmd `0x0D`), 1600 captures | Trigger and end address always a multiple of 8. Phase 0–7 (1 lane), 4–7 (2 lanes), 6–7 (4 lanes). End − trigger = post-trigger bytes + 8 to 56; it changes by 8 between captures of one setting | scratch script |
| 2026-11-28 | 100 | Trigger index error, upstream formula (trigger address, 142 ns), 1.56–250 MSa/s | 1 lane −4.3 to +8.1 samples (261 of 432 captures past ±1); 2 lanes −2.8 to +7.0; 4 lanes −1.0 to +4.0. Jumps of one sample group follow the end − trigger change | scratch script |
| 2026-11-28 | 100 | Trigger delay from the end address (end − post window + phase − crossing) | 216 ns rising, 224 ns falling (27 and 28 ticks of 125 MHz) at 25 MSa/s to 1 GSa/s, the same at levels 0.7–1.5 div (edge slope 3:1 different). Spread in one setting ≤ 1 sample, but 2 lanes at 250 MSa/s ±1.7 | scratch script |
| 2026-11-28 | 100 | 2 lanes at 250 MSa/s, 80 captures | Phase bit 0 gives the sample in the clock (+0.9 for even phase); bit 3 of end − trigger − post bytes gives +1.9 samples when 0. With both: −0.8 to +0.7 | scratch script |
| 2026-11-28 | 100 | Trigger index error, new formula, 1, 2, 4 lanes, depth 4096 and largest, rising and falling, 6 captures | 1.56–250 MSa/s: −1.00 to +0.93 samples, PASS. 500 MSa/s and 1 GSa/s: −2.3 to +2.5 (no limit) | `accuracy trigger` |
| 2026-11-28 | 100 | Offset, open input (CH3, CH4), mean code − 128, 1, 2, 4 lanes | 0.05–10 V/div: 0.0 to +1.0, but 0.2 and 2 V/div +1.8 to +2.9. 20 mV/div +2.2 to +3.2; 10 mV/div +4.9 to +6.8; 5 mV/div +10.4 to +14.1; 2 mV/div +26.8 to +36.5 (input offset 2.2–2.9 mV). Lane count changes it by < 1.5 codes | `accuracy offset` |
| 2026-11-28 | 100 | Low level of the compensation output (CH1, CH2), mean code − 128 | ≥ 0.5 V/div: 0.0, but 2 V/div +2.1 to +3.0, 5 V/div +0.9 to +1.0. Below 0.5 V/div the low level of the output itself is not 0 V (−27 to +20 codes at 2 mV/div) | `accuracy offset` |
| 2026-11-28 | 100 | Gain: compensation output amplitude, CH1 and CH2, 1 MSa/s | 0.5 V/div 2.0002–2.0182 V; 1 V/div 2.0000 V (50 codes); 2 V/div 2.039–2.064 V; 5 and 10 V/div 2.000–2.022 V (5–10 codes). 1, 2, 4 lanes the same. CH2/CH1 +0.6 to +0.9 % at 0.5 V/div, 0.0 % at 1 V/div. PASS | `accuracy gain` |
| 2026-11-28 | 100 | Interleave: mean code of sample i mod 8, flat parts, 0.5 V/div | Low level (0 V) 128.00 on all cores. High level: spread 0.04 (125 MSa/s), 0.6–0.8 (250 MSa/s), 1.9 (500 MSa/s, odd samples 227.0, even 228.0–228.9), 1.1 (1 GSa/s) | `accuracy interleave` |
| 2026-11-28 | 100 | Amplitude against sample rate, CH1, 0.5 and 1 V/div | 125 and 250 MSa/s 2.000–2.012 V; 500 MSa/s 1.980–1.994 V (−0.3 to −1.0 %); 1 GSa/s 1.878–1.879 V (−6.1 %) | scratch script |
| 2026-11-28 | 100 | Time base: compensation output frequency, 1 lane, depth 65536 | 999.958 Hz; 0.39 to 25 MSa/s all within 0.0004 % | `accuracy timebase` |
| 2026-11-28 | 100 | Compensation output rising edge at 1 GSa/s, 10–90 % | 455–462 ns. The edge is too slow to measure the bandwidth | `accuracy timebase` |
| 2026-11-28 | 100 | Verification command | 194 passed in 4.32 s (9.1–12.1 s while other processes held the CPU at 100 %). Also passed with `usb.core.find` patched to raise (I-03) | `uv run pytest -q` |
| 2026-11-28 | 100 | `guilive` with the new trigger index, CPU at 29–100 % (another project) | Steps 1–6, 8–12 PASS (depth 65536 index 32758–32764, Vpp 2.040 V, 1000.0 Hz). Step 7 Run frame rate 1.3–11.7 frames/s in 4 runs (FAIL); the stage 090 code gave 13.0 frames/s in the same conditions | `guilive` |
