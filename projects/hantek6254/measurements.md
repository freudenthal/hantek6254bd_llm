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
