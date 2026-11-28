"""transportcheck: hardware check of the product USB transport (hantek6254.usb.Transport).

Run from the workspace root, with the scope connected:
    uv run --project hantek6254 python .llm\\instruments\\transportcheck\\transportcheck.py

Steps:
  1. Open the scope and run the start-up. Measure the time.
  2. Read the calibration table two times. Compare the reads. Check the length and signature.
  3. Close, open again, read the calibration a third time. Compare.
  4. Save the table to .llm/scratch/transportcheck/calibration.bin.

Exit code 0 = PASS, 1 = FAIL.
"""

import pathlib
import struct
import sys
import time

from hantek6254.usb import Transport, TransportError
from hantek6254.usb.transport import default_backend

OUT_DIR = pathlib.Path(__file__).resolve().parents[2] / "scratch" / "transportcheck"


def main():
    backend = default_backend()
    print(f"libusb DLL: {getattr(backend.lib, '_name', backend.lib)}")
    try:
        t0 = time.perf_counter()
        with Transport(backend=backend) as t:
            t1 = time.perf_counter()
            print(f"open() and start-up: {(t1 - t0) * 1000:.1f} ms")
            ident = "".join(chr(b) if 32 <= b < 127 else "." for b in t.id_string)
            print(f"ID string: {ident}")
            print(f"FPGA version (reset reply bytes 0-1): 0x{t.fpga_version:04X}")
            print(f"Reset reply bytes 0-15: {t.reset_reply[:16].hex(' ')}")
            print(f"0x15E0 info: {t.unknown_info.hex(' ')}")
            c0 = time.perf_counter()
            cal_a = t.read_calibration()
            c1 = time.perf_counter()
            cal_b = t.read_calibration()
            print(f"Calibration read: {len(cal_a)} bytes in {(c1 - c0) * 1000:.1f} ms")
        with Transport(backend=backend) as t:
            cal_c = t.read_calibration()
    except TransportError as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}")
        return 1

    words = struct.unpack("<577H", cal_a)
    print(f"Signature word 576: 0x{words[576]:04X} (expected 0xFBCF)")
    print(f"Words 0-11 (channel 1): {' '.join(f'{w:04X}' for w in words[:12])}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "calibration.bin").write_bytes(cal_a)
    print(f"Saved: {OUT_DIR / 'calibration.bin'}")

    ok = cal_a == cal_b == cal_c and words[576] == 0xFBCF
    print(f"Reads equal: {cal_a == cal_b} (same session), {cal_a == cal_c} (after reopen)")
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
