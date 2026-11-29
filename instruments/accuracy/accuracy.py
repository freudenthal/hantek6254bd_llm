r"""accuracy: hardware validation sweeps (stage 100, 105, 106, 107).

Run from the workspace root:
    uv run --project hantek6254 python .llm\instruments\accuracy\accuracy.py [sweep ...]

Sweeps: offset gain interleave timebase trigger zero amplitude inputs (default: the first
five).
Options: --trim PATH uses a zero trim file (hantek6254 --zero-cal). --gain PATH uses a gain
match file (hantek6254 --gain-cal). --raw sends gain x1 for all data streams (no amplitude
table, no gain match).

Bench: CH1 and CH2 on the probe compensation output (0 to 2 V square, 1 kHz), probe x1, DC.
CH3 and CH4 open. --signal 3,4 tells that the probes are on CH3 and CH4 (offset and gain
sweeps). With --open, all four inputs are open (offset sweep only).

* offset     Mean code of an open input (CH3, CH4) or the low level of the compensation signal
             (CH1, CH2), every range, 1, 2, and 4 lanes. Limit: 2.5 codes (0.1 div) from 128.
             The CH1 and CH2 limit applies at 0.5 V/div and above only: the low level of the
             compensation output is not exactly 0 V.
* gain       Amplitude of the compensation signal, CH1 and CH2, 0.5 to 10 V/div (4 lanes), and
             0.5 and 1 V/div in 1 and 2 lanes. Limit: 3 % from the median of all rows, plus the
             quantization (1 code of the amplitude). CH1 against CH2: 2 %.
* interleave Amplitude of sample i mod 8 (8 to 30 us from the edge, offset DAC dither,
             Scope._phase_amplitudes), 125 MSa/s to 1 GSa/s. Limit: spread 0.5 code at
             500 MSa/s, 0.2 code at 250 MSa/s (stage 107), 1 code at the other rates.
* timebase   Frequency of the compensation signal at each rate with 2 or more periods in a
             65536-sample record. Limit: 0.1 % from the median. Rise time 10-90 % at 1 GSa/s.
* trigger    Edge crossing of the trigger level minus Frame.trigger_index, 1, 2, and 4 lanes,
             1.56 to 1000 MSa/s, rising and falling. Limit: 1 sample at 250 MSa/s and below.
             The crossing is a line fit of the samples within 6 codes of the level.
* zero       Mean code of the open inputs at all ranges, 1 MSa/s to 1 GSa/s. Limit 0.5 code
             at 20 mV/div and above, 2.5 codes (0.1 div) below. Use it with --trim.
* amplitude  Amplitude of the compensation signal 8 to 30 us before and after the edge, with
             offset DAC dither, 125 MSa/s to 1 GSa/s against 25 MSa/s, 0.5 and 1 V/div, 1 and
             2 lanes. Limit: 0.5 %.
* inputs     4 ADC inputs: each --signal channel on each ADC input that it can use (input k
             needs k enabled channels below it), 25 and 250 MSa/s, 0.5 and 1 V/div, against
             the channel alone at 25 MSa/s. Limit: 0.25 %, and core spread 0.2 code at
             250 MSa/s.

Exit code 0 = all limits PASS, 1 = a limit FAIL.
"""

import argparse
import sys

import numpy as np

from hantek6254.acquisition import decode
from hantek6254.analysis.measure import measure, rising_crossings
from hantek6254.device import RANGES, Scope, Settings, Trigger, depths_for, lane_count
from hantek6254.device.calibration import AmplitudeTable, GainMatch
from hantek6254.device.timing import CLOCK, max_rate

CENTER, PER_DIV = 128, 25
failures = []


def check(ok, text):
    if not ok:
        failures.append(text)
    return "PASS" if ok else "FAIL"


def frames(scope, settings, count, trigger=None):
    """Apply the settings, discard one frame (transient), and return count frames."""
    scope.apply(settings)
    trigger = trigger or Trigger(source=settings.channels[0], auto=True)
    scope.capture(trigger)
    return [scope.capture(trigger) for _ in range(count)]


def codes(frame, ch):
    return np.frombuffer(frame.data[frame.channels.index(ch)], dtype=np.uint8).astype(float)


def square_levels(c, guard):
    """Return (low, high) means of a square wave, without `guard` samples after each edge."""
    mid = (c.max() + c.min()) / 2
    high = c > mid
    keep = np.ones(c.size, bool)
    for edge in np.flatnonzero(np.diff(high.astype(int)) != 0):
        keep[edge:edge + guard] = False
    low_part, high_part = c[keep & ~high], c[keep & high]
    return (low_part.mean() if low_part.size else np.nan,
            high_part.mean() if high_part.size else np.nan)


def settings(ranges=1.0, rate=1e6, depth=4096, channels=(0, 1, 2, 3)):
    if not isinstance(ranges, tuple):
        ranges = (ranges,) * 4
    return Settings(ranges=ranges, coupling=("DC",) * 4, rate=rate, depth=depth,
                    channels=channels)


# --- offset ---------------------------------------------------------------------------------

def sweep_offset(scope, all_open, signal):
    print("\n== Offset: mean code - 128 (open input, or low level of the compensation signal)")
    sets = [(0, 1, 2, 3), (0, 1), (2, 3), (0,), (1,), (2,), (3,)]
    print("lanes set       " + " ".join(f"{v * 1000:>7g}mV" if v < 1 else f"{v:>8g}V"
                                        for v in RANGES))
    worst = {}
    for chans in sets:
        rows = {ch: [] for ch in chans}
        for vdiv in RANGES:
            fs = frames(scope, settings(vdiv, 1e6, 4096, chans), 2)
            for ch in chans:
                c = np.concatenate([codes(f, ch) for f in fs])
                if ch in signal and not all_open:
                    low, _ = square_levels(c, 100)
                    rows[ch].append(low - CENTER)
                else:
                    rows[ch].append(c.mean() - CENTER)
        for ch in chans:
            print(f"{lane_count(chans):5d} CH{ch + 1:<2d} {str(tuple(c + 1 for c in chans)):9s} "
                  + " ".join(f"{e:+9.2f}" for e in rows[ch]))
            for vdiv, e in zip(RANGES, rows[ch]):
                limited = all_open or ch not in signal or vdiv >= 0.5
                if limited:
                    key = (ch, vdiv)
                    worst[key] = max(worst.get(key, 0), abs(e))
    bad = sorted((k, v) for k, v in worst.items() if v > 2.5)
    for (ch, vdiv), e in bad:
        check(False, f"offset CH{ch + 1} {vdiv:g} V/div: {e:.2f} codes")
    print("Offset limit 2.5 codes: " + ("PASS" if not bad else
          f"FAIL at {len(bad)} channel/range pairs: "
          + ", ".join(f"CH{ch + 1} {vdiv:g}" for (ch, vdiv), _ in bad)))


# --- gain -----------------------------------------------------------------------------------

def sweep_gain(scope, signal):
    a, b = signal
    print(f"\n== Gain: amplitude of the compensation signal (CH{a + 1}, CH{b + 1}), 5 frames, "
          "1 MSa/s")
    rows = []
    cases = [((0, 1, 2, 3), v) for v in (0.5, 1.0, 2.0, 5.0, 10.0)]
    cases += [((a, b), v) for v in (0.5, 1.0)] + [((a,), v) for v in (0.5, 1.0)]
    cases += [((b,), v) for v in (0.5, 1.0)]
    for chans, vdiv in cases:
        fs = frames(scope, settings(vdiv, 1e6, 4096, chans), 5)
        for ch in signal:
            if ch not in chans:
                continue
            c = np.concatenate([codes(f, ch) for f in fs])
            low, high = square_levels(c, 20)
            clipped = c.min() == 0 or c.max() == 255
            amp = (high - low) / PER_DIV * vdiv
            rows.append((chans, ch, vdiv, low, high, amp, clipped))
    median = float(np.median([r[5] for r in rows if not r[6]]))
    print(f"lanes CH  V/div   low code  high code  amplitude V  from median   quant.  result")
    for chans, ch, vdiv, low, high, amp, clipped in rows:
        err = (amp / median - 1) * 100
        quant = 100 / max(high - low, 1)  # 1 code in percent of the amplitude
        res = check(not clipped and abs(err) <= 3 + quant,
                    f"gain CH{ch + 1} {vdiv:g} V/div lanes {lane_count(chans)}: {err:+.2f} %")
        print(f"{lane_count(chans):5d} CH{ch + 1} {vdiv:5g} {low:10.2f} {high:10.2f} "
              f"{amp:12.4f} {err:+10.2f} % {quant:7.2f} %  {res}")
    print(f"Median amplitude {median:.4f} V")
    for chans in ((0, 1, 2, 3), (a, b)):
        for vdiv in (0.5, 1.0):
            amp = {r[1]: r[5] for r in rows if r[0] == chans and r[2] == vdiv}
            diff = (amp[b] / amp[a] - 1) * 100
            name = f"CH{b + 1} / CH{a + 1} at {vdiv:g} V/div, {lane_count(chans)} lanes"
            res = check(abs(diff) <= 2, "gain " + name)
            print(f"{name}: {diff:+.2f} %  {res}")


# --- interleave -----------------------------------------------------------------------------

def sweep_interleave(scope, signal):
    a, b = signal
    print("\n== Interleave: amplitude of sample i mod 8 (dither), 0.5 V/div")
    cases = [((a,), 1e9), ((b,), 1e9), ((a,), 500e6), ((b,), 500e6), ((a,), 250e6),
             ((a,), 125e6), ((a, b), 500e6), ((a, b), 250e6), ((0, 1, 2, 3), 250e6)]
    for chans, rate in cases:
        for ch in chans:
            if ch not in signal:
                continue
            p = scope._phase_amplitudes(ch, chans, rate, 0.5, CENTER + PER_DIV,
                                        source=a if a in chans else ch)
            spread = p.max() - p.min()
            limit = {500e6: 0.5, 250e6: 0.2}.get(rate, 1.0)
            lanes = lane_count(chans)
            res = check(spread <= limit, f"interleave CH{ch + 1} {lanes} lanes "
                        f"{scope.rate / 1e6:g} MSa/s: {spread:.2f} codes")
            print(f"{lanes} lanes {scope.rate / 1e6:5g} MSa/s CH{ch + 1}: phase amplitudes "
                  + " ".join(f"{v:7.2f}" for v in p) + f", spread {spread:.2f} (limit "
                  f"{limit:g})  {res}")


# --- zero (stage 105) -----------------------------------------------------------------------

def sweep_zero(scope, open_channels):
    print("\n== Zero: mean code - 128 of the open inputs, CH "
          + ", ".join(str(ch + 1) for ch in open_channels))
    print("rate MSa/s CH  " + " ".join(f"{v * 1000:>6g}mV" if v < 1 else f"{v:>7g}V"
                                     for v in RANGES))
    bad = []
    for rate in (1e6, 125e6, 250e6, 500e6, 1e9):
        groups = [open_channels] if rate <= max_rate(len(open_channels)) else \
            [(ch,) for ch in open_channels]
        for chans in groups:
            rows = {ch: [] for ch in chans}
            for vdiv in RANGES:
                fs = frames(scope, settings(vdiv, rate, 4096, chans), 8 if vdiv <= 0.01 else 2)
                for ch in chans:
                    e = np.concatenate([codes(f, ch) for f in fs]).mean() - CENTER
                    rows[ch].append(e)
                    if abs(e) > (0.5 if vdiv >= 0.02 else 2.5):
                        bad.append((rate, ch, vdiv, e))
            for ch in chans:
                print(f"{rate / 1e6:10g} CH{ch + 1} " + " ".join(f"{e:+8.2f}" for e in rows[ch]))
    for rate, ch, vdiv, e in bad:
        check(False, f"zero CH{ch + 1} {vdiv:g} V/div {rate / 1e6:g} MSa/s: {e:+.2f} codes")
    print("Zero limit 0.5 code (2.5 below 20 mV/div): "
          + ("PASS" if not bad else f"FAIL at {len(bad)} points"))


# --- amplitude against rate (stage 105) -----------------------------------------------------

def window_levels(scope, chans, rate, vdiv):
    """Amplitude in volts of each channel in `chans` (dithered, Scope._phase_amplitudes)."""
    return {ch: scope._phase_amplitudes(ch, chans, rate, vdiv,
                                        CENTER + round(PER_DIV / 2 / vdiv),
                                        source=chans[0]).mean() / PER_DIV * vdiv
            for ch in chans}


def sweep_amplitude(scope, signal):
    a, b = signal
    print(f"\n== Amplitude against rate: CH{a + 1}, CH{b + 1}, 8 to 30 us from the edge, dither")
    for chans in ((a,), (b,), (a, b)):
        for vdiv in (0.5, 1.0):
            ref = window_levels(scope, chans, 25e6, vdiv)
            for rate in (125e6, 250e6, 500e6, 1e9):
                if rate > max_rate(lane_count(chans)):
                    continue
                amp = window_levels(scope, chans, rate, vdiv)
                for ch in chans:
                    err = (amp[ch] / ref[ch] - 1) * 100
                    res = check(abs(err) <= 0.5, f"amplitude CH{ch + 1} {vdiv:g} V/div "
                                f"{rate / 1e6:g} MSa/s lanes {len(chans)}: {err:+.2f} %")
                    print(f"lanes {len(chans)} CH{ch + 1} {vdiv:4g} V/div {rate / 1e6:5g} MSa/s:"
                          f" {amp[ch]:.4f} V, 25 MSa/s {ref[ch]:.4f} V, {err:+6.2f} %  {res}")


# --- ADC input positions (stage 107) --------------------------------------------------------

def sweep_inputs(scope, signal):
    print("\n== ADC inputs (4 ADC inputs): the same channel on each input it can use, against "
          "the channel alone at 25 MSa/s")
    for ch in signal:
        for vdiv in (0.5, 1.0):
            level = CENTER + round(PER_DIV / 2 / vdiv)
            ref = scope._phase_amplitudes(ch, (ch,), 25e6, vdiv, level).mean()
            for k in range(min(ch, 3) + 1):
                chans = tuple(range(k)) + (ch,)
                for rate in (25e6, 250e6):
                    p = scope._phase_amplitudes(ch, chans, rate, vdiv, level)
                    err = (p.mean() / ref - 1) * 100
                    spread = p.max() - p.min()
                    ok = abs(err) <= 0.25 and (rate < 250e6 or spread <= 0.2)
                    res = check(ok, f"inputs CH{ch + 1} input {k + 1} {vdiv:g} V/div "
                                f"{rate / 1e6:g} MSa/s: {err:+.2f} %, spread {spread:.2f}")
                    print(f"CH{ch + 1} input {k + 1} channels {str([c + 1 for c in chans]):13s}"
                          f" {vdiv:4g} V/div {rate / 1e6:4g} MSa/s: {err:+6.2f} %, core spread "
                          f"{spread:.2f} codes  {res}")


# --- timebase -------------------------------------------------------------------------------

def sweep_timebase(scope):
    print("\n== Time base: frequency of the compensation signal, 1 lane, depth 65536")
    rows = []
    for divider in (5, 10, 20, 40, 80, 160, 320):
        rate = CLOCK / divider
        fs = frames(scope, settings(1.0, rate, 65536, (0,)), 3,
                    Trigger(source=0, level=CENTER + 25, auto=False))
        freqs = [measure(decode(f).volts[0], scope.rate, 0.08).frequency for f in fs]
        rows.append((scope.rate, float(np.mean(freqs)), float(np.std(freqs))))
    median = float(np.median([r[1] for r in rows]))
    for rate, f, sd in rows:
        err = (f / median - 1) * 100
        res = check(abs(err) <= 0.1, f"timebase {rate / 1e6:g} MSa/s {err:+.4f} %")
        print(f"{rate / 1e6:9.4f} MSa/s: {f:10.3f} Hz (sd {sd:.3f}), {err:+.4f} %  {res}")
    print(f"Median {median:.3f} Hz")
    fs = frames(scope, settings(0.5, 1e9, 65536, (0,)), 3,
                Trigger(source=0, level=CENTER + 50, auto=False))
    for f in fs:
        c = codes(f, 0)
        k = f.trigger_index
        low, high = c[: k - 20000].mean(), c[k + 20000:].mean()
        t10, t90 = low + 0.1 * (high - low), low + 0.9 * (high - low)
        seg = c[k - 5000: k + 15000]
        i10 = np.flatnonzero(seg >= t10)[0]
        i90 = np.flatnonzero(seg >= t90)[0]
        print(f"Rise time 10-90 % at 1 GSa/s: {(i90 - i10):.0f} ns (low {low:.1f}, high {high:.1f})")


# --- trigger --------------------------------------------------------------------------------

def edge_crossing(c, k, level):
    """Crossing of `level` near index k on a rising edge: a line fit of the samples within 6
    codes of the level, or linear interpolation if the edge is steep."""
    x = rising_crossings(c, level - 10, level, level + 10)
    if not x.size:
        return None
    x0 = float(x[np.argmin(np.abs(x - k))])
    i = int(x0)
    lo = i
    while lo > 0 and c[lo - 1] >= level - 6:
        lo -= 1
    hi = i + 1
    while hi < c.size - 1 and c[hi + 1] <= level + 6:
        hi += 1
    if hi - lo < 4:
        return x0
    n = np.arange(lo, hi + 1)
    b, a = np.polyfit(n, c[lo:hi + 1], 1)
    return (level - a) / b if b > 0 else x0


def rates_for(lanes):
    rates = [CLOCK / d for d in (80, 20, 10, 5, 4, 3)] + [CLOCK / 2.5, CLOCK]
    m = 2
    while CLOCK * m <= max_rate(lanes):
        rates.append(CLOCK * m)
        m *= 2
    return rates


def sweep_trigger(scope, count, signal):
    a, b = signal
    print(f"\n== Trigger index: crossing - index, {count} captures, level 1 V at 1 V/div, "
          f"source CH{a + 1}")
    level = CENTER + 25
    spare = next(c for c in range(4) if c not in signal)
    three = tuple(c for c in range(4) if c != spare)  # stage 107: unused channel in lane 4
    for chans in ((a,), (a, b), three, (0, 1, 2, 3)):
        lanes = lane_count(chans)
        for depth in (4096, depths_for(lanes)[-1]):
            for rate in rates_for(lanes):
                for falling in (False, True):
                    trig = Trigger(source=a, falling=falling, level=level, auto=False)
                    fs = frames(scope, settings(1.0, rate, depth, chans), count, trig)
                    errs = []
                    for f in fs:
                        c = codes(f, a)
                        lv = level
                        if falling:
                            c, lv = 255 - c, 255 - level
                        x = edge_crossing(c, f.trigger_index, lv)
                        errs.append(np.nan if x is None else x - f.trigger_index)
                    errs = np.array(errs)
                    limited = scope.rate <= 250e6
                    ok = bool(np.all(np.abs(errs) <= 1)) if limited else True
                    res = check(ok, f"trigger {lanes} lanes depth {depth} "
                                    f"{scope.rate / 1e6:g} MSa/s {'F' if falling else 'R'}")
                    print(f"{lanes} lanes {depth:5d} {scope.rate / 1e6:9.4f} MSa/s "
                          f"{'F' if falling else 'R'}: min {np.nanmin(errs):+5.2f} max "
                          f"{np.nanmax(errs):+5.2f}  {res if limited else '(no limit)'}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("sweeps", nargs="*",
                        default=["offset", "gain", "interleave", "timebase", "trigger"])
    parser.add_argument("--open", action="store_true", help="All inputs are open.")
    parser.add_argument("--count", type=int, default=6, help="Captures for each trigger case.")
    parser.add_argument("--signal", default="1,2",
                        help="The two inputs on the compensation output, for example 3,4.")
    parser.add_argument("--trim", help="Zero trim file to use.")
    parser.add_argument("--gain", help="Gain match file to use.")
    parser.add_argument("--raw", action="store_true", help="No amplitude table (gain x1).")
    args = parser.parse_args()
    signal = tuple(sorted(int(x) - 1 for x in args.signal.split(",")))
    if len(signal) != 2 or not all(0 <= ch <= 3 for ch in signal) or signal[0] == signal[1]:
        sys.exit("--signal needs two different inputs from 1 to 4.")
    with Scope(zero_trim_path=args.trim, gain_match_path=args.gain) as scope:
        if args.raw:
            scope.amplitude = AmplitudeTable.unity()
            scope.gain_match = GainMatch(scope.device_id)
        print(f"Zero trim: {len(scope.zero_trim)} points. Gain match: "
              f"{len(scope.gain_match)} entries. Amplitude table: "
              + ("not used" if args.raw else "valid" if scope.amplitude.valid else "unity"))
        for name in args.sweeps:
            if name == "offset":
                sweep_offset(scope, args.open, signal)
            elif name == "gain":
                sweep_gain(scope, signal)
            elif name == "interleave":
                sweep_interleave(scope, signal)
            elif name == "timebase":
                sweep_timebase(scope)
            elif name == "trigger":
                sweep_trigger(scope, args.count, signal)
            elif name == "zero":
                sweep_zero(scope, tuple(range(4)) if args.open
                           else tuple(ch for ch in range(4) if ch not in signal))
            elif name == "amplitude":
                sweep_amplitude(scope, signal)
            elif name == "inputs":
                sweep_inputs(scope, signal)
            else:
                sys.exit(f"Unknown sweep {name}")
    print("\nRESULT: " + ("PASS" if not failures else f"FAIL ({len(failures)})"))
    for text in failures:
        print("  FAIL " + text)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
