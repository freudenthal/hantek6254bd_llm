"""capturecheck: hardware check of the product device layer (hantek6254.device.Scope).

Run from the workspace root, with the scope connected:
    uv run --project hantek6254 python -I -B .llm\\instruments\\capturecheck\\capturecheck.py
    uv run --project hantek6254 python -I -B .llm\\instruments\\capturecheck\\capturecheck.py --signal
    uv run --project hantek6254 python -I -B .llm\\instruments\\capturecheck\\capturecheck.py --ac
    uv run --project hantek6254 python -I -B .llm\\instruments\\capturecheck\\capturecheck.py --first [--cycles N]

Default (no signal needed): auto-trigger captures in 1, 2, 3, and 4 channel modes at 1 MSa/s,
smallest and largest depth. Checks the frame shape and that read_frozen() of the same address
gives the same bytes. Prints the code mean, minimum, and maximum per channel.

--signal: CH1 (and CH2) on the probe compensation output, probe x1. Normal rising-edge
trigger on CH1 at --scale V/div (default 1.0), 500 kSa/s. One frame is discarded (the first
frame after open() reads high, G-18), then 5 frames. Checks peak-to-peak against --pp
(default 1.8-2.2 V: this scope's output is 0 to 2 V), frequency 980-1020 Hz, and the trigger
index against the measured edge.

--ac (stage 200): CH1 on the compensation output, 1 V/div, 500 kSa/s: DC, then AC, then DC
again (1 s wait and one discarded frame after each change; 3 frames each). PASS: DC mean
+1.0 V +- 0.1 V, AC mean within 1 code of 0, AC plateau amplitude (high - low) within 2 % of
DC. Prints the tilt of the AC plateaus. A bare Scope (no user file).

--first (stage 200): each of --cycles (default 5) does what the GUI worker does at open, on
the scope of the application (scope_factory()): open(), apply() (as --signal), the generator
default (off). Then frame 1 and frame 2 with the --signal trigger, close, 1 s wait. Error =
max(|Vpp1 / Vpp2 - 1|, |mean1 - mean2| / Vpp2). PASS: worst error <= 2 % (G-18).

Exit code 0 = PASS, 1 = FAIL.
"""

import argparse
import statistics
import sys

sys.dont_write_bytecode = True

import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gencheck"))
from gencheck import levels  # noqa: E402

from hantek6254.acquisition.decode import CENTER, CODES_PER_DIV, decode  # noqa: E402
from hantek6254.analysis.measure import measure  # noqa: E402
from hantek6254.device import (  # noqa: E402
    GeneratorSettings,
    Scope,
    Settings,
    Trigger,
    depths_for,
    lane_count,
)
from hantek6254.gui.app import scope_factory  # noqa: E402
from hantek6254.usb import TransportError  # noqa: E402

MODES = ((0,), (0, 1), (0, 1, 2), (0, 1, 2, 3))
SIGNAL_RATE = 500_000
AC_MEAN_CODES = 1.0
AC_AMPLITUDE = 0.02
DC_MEAN = (0.9, 1.1)
FIRST_LIMIT = 0.02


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


def signal_settings(scale):
    return Settings(ranges=(scale, scale, 1.0, 1.0), coupling=("DC",) * 4, rate=SIGNAL_RATE,
                    depth=4096, channels=(0, 1))


def signal_trigger(scale, pp_lo, pp_hi):
    """Normal rising edge on CH1 at the middle of the square wave."""
    level = CENTER + CODES_PER_DIV * (pp_lo + pp_hi) / 4 / scale
    return Trigger(source=0, falling=False, level=level, auto=False)


def check_signal(scope, scale, pp_lo, pp_hi):
    rate = scope.apply(signal_settings(scale))
    trigger = signal_trigger(scale, pp_lo, pp_hi)
    level = trigger.level
    scope.capture(trigger)  # discarded: the first frame after open() reads high (G-18)
    ok = True
    for n in range(5):
        frame = scope.capture(trigger)
        lo, hi = min(frame.data[0]), max(frame.data[0])
        pp = (hi - lo) * scale / CODES_PER_DIV
        edges = rising_edges(frame.data[0], level)
        freq = (len(edges) - 1) * rate / (edges[-1] - edges[0]) if len(edges) > 1 else 0.0
        err = min(abs(e - frame.trigger_index) for e in edges) if edges else None
        good = pp_lo < pp < pp_hi and 980 < freq < 1020 and err is not None and err < 10
        ok &= good
        ch2 = ""
        if len(frame.data) > 1:
            lo2, hi2 = min(frame.data[1]), max(frame.data[1])
            ch2 = f" | CH2 p-p {(hi2 - lo2) * scale / CODES_PER_DIV:.3f} V"
        print(f"Edge capture {n + 1}: CH1 p-p {pp:.3f} V, {freq:.1f} Hz, trigger index "
              f"{frame.trigger_index}, nearest edge error {err} samples{ch2}: "
              f"{'OK' if good else 'BAD'}")
    return ok


def plateau_tilt(volts):
    """Mean tilt of the full high and low plateaus: (first 10 % - last 10 %) of each, edges
    (5 % of the plateau at each end) excluded. Volts (high, low)."""
    mid = (float(volts.min()) + float(volts.max())) / 2
    high = volts > mid
    change = np.flatnonzero(np.diff(high.astype(np.int8))) + 1
    tilts = {True: [], False: []}
    for start, end in zip(change[:-1], change[1:]):
        part = volts[start:end]
        n = len(part)
        if n < 40:
            continue
        core = part[n // 20:n - n // 20]
        k = max(1, len(core) // 10)
        tilts[bool(high[start])].append(float(core[:k].mean() - core[-k:].mean()))
    mean = lambda values: statistics.fmean(values) if values else float("nan")  # noqa: E731
    return mean(tilts[True]), mean(tilts[False])


def coupling_run(scope, coupling, scale=1.0, frames=3):
    """Mean, plateau low and high, Vpp, frequency and tilt of CH1, averaged over frames."""
    settings = Settings(ranges=(scale, 1.0, 1.0, 1.0), coupling=(coupling, "DC", "DC", "DC"),
                        rate=SIGNAL_RATE, depth=4096, channels=(0,))
    rate = scope.apply(settings)
    level = CENTER + (CODES_PER_DIV / scale if coupling == "DC" else 0)
    trigger = Trigger(source=0, falling=False, level=level, auto=True)
    time.sleep(1.0)
    scope.capture(trigger)  # discarded: the relays and the AC capacitor settle
    rows = []
    for _ in range(frames):
        wave = decode(scope.capture(trigger))
        volts = wave.volts[0]
        m = measure(volts, rate, 2 * scale / CODES_PER_DIV, wave.clipped[0])
        lo, hi, _ = levels(volts)
        tilt_hi, tilt_lo = plateau_tilt(volts)
        rows.append((float(volts.mean()), lo, hi, m.peak_to_peak, m.frequency or 0.0,
                     tilt_hi, tilt_lo))
    mean, lo, hi, vpp, freq, tilt_hi, tilt_lo = (statistics.fmean(c) for c in zip(*rows))
    print(f"{coupling}: mean {mean:+.4f} V, low {lo:+.4f}, high {hi:+.4f}, high - low "
          f"{hi - lo:.4f} V, Vpp {vpp:.4f}, f {freq:.1f} Hz, tilt high {tilt_hi * 1000:+.1f} mV, "
          f"low {tilt_lo * 1000:+.1f} mV ({(tilt_hi / (hi - lo)) * 100:+.2f} % of high - low)")
    return mean, hi - lo


def check_ac(scope, scale=1.0):
    dc1 = coupling_run(scope, "DC", scale)
    ac = coupling_run(scope, "AC", scale)
    dc2 = coupling_run(scope, "DC", scale)
    code = scale / CODES_PER_DIV
    ok = True
    for name, (mean, _) in (("DC first", dc1), ("DC again", dc2)):
        good = DC_MEAN[0] <= mean <= DC_MEAN[1]
        ok &= good
        print(f"{'PASS' if good else 'FAIL'}  {name} mean {mean:+.4f} V (limit "
              f"{DC_MEAN[0]:+.1f} to {DC_MEAN[1]:+.1f} V)")
    good = abs(ac[0]) <= AC_MEAN_CODES * code
    ok &= good
    print(f"{'PASS' if good else 'FAIL'}  AC mean {ac[0]:+.4f} V ({ac[0] / code:+.2f} codes, "
          f"limit {AC_MEAN_CODES:g} code)")
    dc_amp = (dc1[1] + dc2[1]) / 2
    ratio = ac[1] / dc_amp - 1
    good = abs(ratio) <= AC_AMPLITUDE
    ok &= good
    print(f"{'PASS' if good else 'FAIL'}  AC plateau amplitude {ac[1]:.4f} V against DC "
          f"{dc_amp:.4f} V ({ratio * 100:+.2f} %, limit {AC_AMPLITUDE * 100:g} %)")
    return ok


def check_first(cycles, scale, pp_lo, pp_hi):
    worst = 0.0
    for n in range(cycles):
        scope = scope_factory()()
        scope.open()
        try:
            rate = scope.apply(signal_settings(scale))
            scope.set_generator(GeneratorSettings())
            trigger = signal_trigger(scale, pp_lo, pp_hi)
            results = []
            for _ in range(2):
                wave = decode(scope.capture(trigger))
                volts = wave.volts[0]
                m = measure(volts, rate, 2 * scale / CODES_PER_DIV, wave.clipped[0])
                results.append((m.peak_to_peak, float(volts.mean())))
        finally:
            scope.close()
        (vpp1, mean1), (vpp2, mean2) = results
        error = max(abs(vpp1 / vpp2 - 1), abs(mean1 - mean2) / vpp2)
        worst = max(worst, error)
        print(f"Cycle {n + 1}: frame 1 Vpp {vpp1:.4f} V, mean {mean1:+.4f} V; frame 2 Vpp "
              f"{vpp2:.4f} V, mean {mean2:+.4f} V; error {error * 100:.2f} %")
        time.sleep(1.0)
    ok = worst <= FIRST_LIMIT
    print(f"{'PASS' if ok else 'FAIL'}  worst first-frame error {worst * 100:.2f} % (limit "
          f"{FIRST_LIMIT * 100:g} %)")
    return ok


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--signal", action="store_true")
    mode.add_argument("--ac", action="store_true")
    mode.add_argument("--first", action="store_true")
    parser.add_argument("--cycles", type=int, default=5)
    parser.add_argument("--scale", type=float, default=1.0)
    parser.add_argument("--pp", type=float, nargs=2, default=(1.8, 2.2))
    args = parser.parse_args()
    try:
        if args.first:
            ok = check_first(args.cycles, args.scale, *args.pp)
        else:
            t0 = time.perf_counter()
            with Scope() as scope:
                print(f"open() with front-end init: {(time.perf_counter() - t0) * 1000:.1f} ms")
                if args.signal:
                    ok = check_signal(scope, args.scale, *args.pp)
                elif args.ac:
                    ok = check_ac(scope, args.scale)
                else:
                    ok = check_auto(scope)
    except TransportError as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}")
        return 1
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
