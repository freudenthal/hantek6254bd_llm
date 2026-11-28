r"""voltcheck: hardware check of calibration decode and volts conversion (stage 060).

Run from the workspace root:
    uv run --project hantek6254 python .llm\instruments\voltcheck\voltcheck.py
    uv run --project hantek6254 python .llm\instruments\voltcheck\voltcheck.py --simulated

Scope: CH1 and CH2 on the compensation output (0 to 2 V, 1 kHz), probe x1, DC.
1. Decode the factory calibration table. Check that no used word is unset. Print the midpoints.
2. Discard the first frame after open() (stage 050 transient).
3. At 0.5 and 1 V/div, 500 kSa/s, depth 4096, normal rising trigger at 1.0 V: 3 frames. Decode
   to volts. Check low level 0 +/- 0.1 V, high level 2.0 +/- 0.1 V, 980-1020 Hz, no clipping.
--simulated: the same checks on SimulatedScope with a 0 to 2 V, 1 kHz square on CH1 and CH2.

Exit code 0 = PASS, 1 = FAIL.
"""

import argparse
import sys
import time

import numpy as np

from hantek6254.acquisition import DEFAULT_SIGNALS, SimulatedScope, decode, square, volts_to_code
from hantek6254.device import Scope, Settings, Trigger
from hantek6254.usb import TransportError


def check_calibration(cal):
    missing = cal.missing()
    print(f"Calibration: {len(missing)} used words unset {missing[:8]}")
    for ch in range(4):
        parts = []
        for vdiv, name in ((0.1, "<=0.1V"), (1.0, "<=1V"), (10.0, ">1V")):
            mids = " ".join(f"{cal.midpoint(ch, vdiv, n):5}" for n in (1, 2, 4))
            parts.append(f"{name} [{mids}]")
        print(f"  CH{ch + 1} midpoints (1, 2, 4 ADC inputs): " + "  ".join(parts))
    return not missing


def levels(volts):
    low, high = volts[volts < 1.0], volts[volts >= 1.0]
    return (float(np.median(low)) if low.size else float("nan"),
            float(np.median(high)) if high.size else float("nan"))


def frequency(volts, rate):
    edges = np.flatnonzero(np.diff((volts >= 1.0).astype(int)) == 1)
    return (len(edges) - 1) * rate / (edges[-1] - edges[0]) if len(edges) > 1 else 0.0


def check_volts(scope):
    ok = True
    scope.apply(Settings(ranges=(1.0,) * 4, coupling=("DC",) * 4, rate=500_000, depth=4096,
                         channels=(0, 1)))
    scope.capture(Trigger(auto=True))   # discard the first frame after open()
    for scale in (0.5, 1.0):
        rate = scope.apply(Settings(ranges=(scale, scale, 1.0, 1.0), coupling=("DC",) * 4,
                                    rate=500_000, depth=4096, channels=(0, 1)))
        for n in range(3):
            frame = scope.capture(Trigger(source=0, level=volts_to_code(1.0, scale), auto=False))
            wave = decode(frame)
            parts = []
            for ch, volts, clipped in zip(wave.channels, wave.volts, wave.clipped):
                low, high = levels(volts)
                freq = frequency(volts, rate)
                good = (abs(low) <= 0.1 and abs(high - 2.0) <= 0.1 and 980 <= freq <= 1020
                        and not clipped)
                ok &= good
                parts.append(f"CH{ch + 1} low {low:+.3f} V high {high:+.3f} V {freq:7.1f} Hz"
                             f"{' CLIPPED' if clipped else ''} {'OK' if good else 'BAD'}")
            print(f"{scale} V/div frame {n + 1}: " + " | ".join(parts))
    return ok


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--simulated", action="store_true")
    args = parser.parse_args()
    if args.simulated:
        comp = square(0.0, 2.0, 1000.0)
        device = SimulatedScope(signals=(comp, comp) + DEFAULT_SIGNALS[2:])
    else:
        device = Scope()
    try:
        t0 = time.perf_counter()
        with device as scope:
            print(f"open(): {(time.perf_counter() - t0) * 1000:.1f} ms")
            ok = check_calibration(scope.calibration)
            ok &= check_volts(scope)
    except TransportError as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}")
        return 1
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
