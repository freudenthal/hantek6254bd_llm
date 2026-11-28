"""capturecheck: hardware check of the product device layer (hantek6254.device.Scope).

Run from the workspace root, with the scope connected:
    uv run --project hantek6254 python .llm\\instruments\\capturecheck\\capturecheck.py
    uv run --project hantek6254 python .llm\\instruments\\capturecheck\\capturecheck.py --signal

Default (no signal needed): auto-trigger captures in 1, 2, 3, and 4 channel modes at 1 MSa/s,
smallest and largest depth. Checks the frame shape and that read_frozen() of the same address
gives the same bytes. Prints the code mean, minimum, and maximum per channel.

--signal: CH1 (and CH2) on the probe compensation output, probe x1. Normal rising-edge
trigger on CH1 at --scale V/div (default 0.2), 500 kSa/s. Checks peak-to-peak against --pp
(default 0.17-0.24 V, the upstream SAMPLE output), frequency 980-1020 Hz, and the trigger index
against the measured edge. This scope's output is 0 to 2 V: use --scale 1.0 --pp 1.8 2.2.

Exit code 0 = PASS, 1 = FAIL.
"""

import argparse
import statistics
import sys
import time

from hantek6254.device import Scope, Settings, Trigger, depths_for, lane_count
from hantek6254.usb import TransportError

MODES = ((0,), (0, 1), (0, 1, 2), (0, 1, 2, 3))


def stats(codes):
    return statistics.fmean(codes), min(codes), max(codes)


def rising_edges(codes, level):
    return [i for i in range(1, len(codes)) if codes[i - 1] < level <= codes[i]]


def check_auto(scope):
    ok = True
    for channels in MODES:
        lanes = lane_count(channels)
        for depth in (depths_for(lanes)[0], depths_for(lanes)[-1]):
            settings = Settings(ranges=(1.0,) * 4, coupling=("DC",) * 4, rate=1_000_000,
                                depth=depth, channels=channels)
            rate = scope.apply(settings)
            t0 = time.perf_counter()
            frame = scope.capture(Trigger(source=channels[0], level=250, auto=True))
            dt = (time.perf_counter() - t0) * 1000
            shape_ok = (len(frame.data) == len(channels)
                        and all(len(ch) == depth for ch in frame.data))
            again = scope.read_frozen(frame.start_address)
            same = again == frame.data
            ok &= shape_ok and same
            parts = " ".join(f"CH{c + 1} {m:6.2f} [{lo:3}-{hi:3}]"
                             for c, (m, lo, hi) in zip(channels, map(stats, frame.data)))
            print(f"{len(channels)} ch, {lanes} lanes, depth {depth:5}, {rate / 1e6:g} MSa/s: "
                  f"{dt:6.1f} ms, triggered {frame.triggered}, start 0x{frame.start_address:04X}, "
                  f"shape {'OK' if shape_ok else 'BAD'}, reread {'same' if same else 'DIFFERENT'} | "
                  f"{parts}")
    return ok


def check_signal(scope, scale, pp_lo, pp_hi):
    rate = scope.apply(Settings(ranges=(scale, scale, 1.0, 1.0), coupling=("DC",) * 4,
                                rate=500_000, depth=4096, channels=(0, 1)))
    level = 128 + 25 * (pp_lo + pp_hi) / 4 / scale  # the middle of the square wave
    ok = True
    for n in range(5):
        frame = scope.capture(Trigger(source=0, falling=False, level=level, auto=False))
        lo, hi = min(frame.data[0]), max(frame.data[0])
        pp = (hi - lo) * scale / 25
        edges = rising_edges(frame.data[0], level)
        freq = (len(edges) - 1) * rate / (edges[-1] - edges[0]) if len(edges) > 1 else 0.0
        err = min(abs(e - frame.trigger_index) for e in edges) if edges else None
        good = pp_lo < pp < pp_hi and 980 < freq < 1020 and err is not None and err < 10
        ok &= good
        ch2 = ""
        if len(frame.data) > 1:
            lo2, hi2 = min(frame.data[1]), max(frame.data[1])
            ch2 = f" | CH2 p-p {(hi2 - lo2) * scale / 25:.3f} V"
        print(f"Edge capture {n + 1}: CH1 p-p {pp:.3f} V, {freq:.1f} Hz, trigger index "
              f"{frame.trigger_index}, nearest edge error {err} samples{ch2}: "
              f"{'OK' if good else 'BAD'}")
    return ok


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--signal", action="store_true")
    parser.add_argument("--scale", type=float, default=0.2)
    parser.add_argument("--pp", type=float, nargs=2, default=(0.17, 0.24))
    args = parser.parse_args()
    try:
        t0 = time.perf_counter()
        with Scope() as scope:
            print(f"open() with front-end init: {(time.perf_counter() - t0) * 1000:.1f} ms")
            ok = check_signal(scope, args.scale, *args.pp) if args.signal else check_auto(scope)
    except TransportError as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}")
        return 1
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
