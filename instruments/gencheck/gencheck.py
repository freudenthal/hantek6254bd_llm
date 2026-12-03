"""gencheck: signal generator (DDS) loopback checks on the real scope (stages 120, 200).

The generator output ("Gen Out") must be on CH1 (BNC cable or probe at x1). Other inputs may
be open. Commands as `references/hantek-sdk.md` §60 (read from HTHardDll.dll). Run from the
workspace root:

  uv run --project hantek6254 python -I -B .llm/instruments/gencheck/gencheck.py info
  uv run --project hantek6254 python -I -B .llm/instruments/gencheck/gencheck.py raw
  uv run --project hantek6254 python -I -B .llm/instruments/gencheck/gencheck.py [sweep [MAX_HZ]] | keep | live [--raw]

`sweep` (default) checks amplitude, offset, DC, square duty, ramp, and 1 Hz to 25 MHz.
`keep` checks the state after close and reopen. `live` changes the settings while on.
`sweep`, `keep` and `live` use the scope of the application (`scope_factory()`, stage 200: the
generator trim and the volts correction of the user files). `--raw` uses a bare `Scope` (no
user file) for them. `info` prints the DDS calibration words (EEPROM 0x15E0) and the FPGA
version. `raw` sends one 1 kHz sine, 1 V amplitude on a bare `Scope`, measures CH1, then
switches the output off. Exit 0 = all PASS.
"""

from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import dataclasses  # noqa: E402
import math  # noqa: E402
import struct  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

from hantek6254.acquisition.decode import CODES_PER_DIV, decode, volts_to_code  # noqa: E402
from hantek6254.analysis.measure import measure  # noqa: E402
from hantek6254.device.generator import GeneratorSettings  # noqa: E402
from hantek6254.device.scope import Scope, Settings, Trigger  # noqa: E402
from hantek6254.gui.app import scope_factory  # noqa: E402
from hantek6254.gui.controls import timebase_rate  # noqa: E402

KINDS = {0: "sine", 1: "ramp", 2: "square", 4: "dc"}

# sweep limits, stage 200: 2 x the worst error of two runs on scope_factory() (trim and volts
# correction), rounded up to 0.5 % and 5 mV, not tighter than 1.5 %. Worst errors: amplitude
# +0.76 % (-2.22 % at 100 mV); offset and DC -15.9 mV at 0 V, 0.85 % of the set value at
# +-1 to +-2 V. Stage 120 limits (bare Scope, factory scale, G-12): 7 %, 10 %, 5 % + 25 mV.
AMP_LIMIT = 2.0
"""Percent, amplitude 200 mV and more."""
AMP_LIMIT_SMALL = 4.5
"""Percent, amplitude below 200 mV."""
OFFSET_GAIN = 0.02
"""Offset and DC limit: OFFSET_GAIN x |set value| + OFFSET_ZERO volts."""
OFFSET_ZERO = 0.035


def open_scope(raw: bool = False) -> Scope:
    """The scope of the application (user files), or a bare Scope with `raw`. Not opened."""
    return Scope() if raw else scope_factory()()


def capture_ch1(scope: Scope, seconds_per_div: float, scale: float = 1.0,
                depth: int = 16384, level: float = 0.0):
    """Apply CH1 alone, discard one frame, and return (volts, rate, measurement)."""
    rate = timebase_rate(seconds_per_div, 1, depth)
    settings = Settings(ranges=(scale, 1.0, 1.0, 1.0), coupling=("DC",) * 4, rate=rate,
                        depth=depth, channels=(0,))
    rate = scope.apply(settings)
    trigger = Trigger(0, False, max(1.0, min(254.0, volts_to_code(level, scale))), True)
    scope.capture(trigger)
    wave = decode(scope.capture(trigger))
    volts = wave.volts[0]
    return volts, rate, measure(volts, rate, 2 * scale / CODES_PER_DIV, wave.clipped[0])


def report(name: str, ok: bool, text: str) -> bool:
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {text}")
    return ok


def setup(scope: Scope, kind: int, freq: float, amp_mv: int, offset_mv: int,
          duty: float = 0.5) -> None:
    """Set the generator with the product code (Scope.set_generator)."""
    scope.set_generator(GeneratorSettings(KINDS[kind], freq, amp_mv / 1000, offset_mv / 1000,
                                          duty, True))


def output_off(scope: Scope) -> None:
    scope.set_generator(dataclasses.replace(scope.generator or GeneratorSettings(),
                                            enabled=False))


def describe(scope: Scope) -> None:
    correction = scope.volts_cal
    print(f"dds_scale {scope.dds_scale:.4f}, generator trim {correction.generator or 'none'}, "
          f"volts factors {len(correction)}")


def raw() -> int:
    """First test: 1 kHz sine, 1000 mV amplitude (2 Vpp), offset 0, then off."""
    ok = True
    with Scope() as scope:
        describe(scope)
        volts, rate, m = capture_ch1(scope, 1e-3)
        print(f"before: Vpp {m.peak_to_peak:.3f} V, mean {m.mean:+.3f} V")
        setup(scope, 0, 1000.0, 1000, 0)
        time.sleep(0.2)
        volts, rate, m = capture_ch1(scope, 1e-3)
        freq = m.frequency or 0.0
        ok &= report("sine 1 kHz", abs(freq - 1000) < 1 and abs(m.peak_to_peak - 2.0) < 0.06
                     and abs(m.mean) < 0.05,
                     f"freq {freq:.2f} Hz, Vpp {m.peak_to_peak:.3f} V, mean {m.mean:+.3f} V, "
                     f"max {m.maximum:+.3f}, min {m.minimum:+.3f}, clipped {m.clipped}")
        output_off(scope)
        time.sleep(0.2)
        volts, rate, m = capture_ch1(scope, 1e-3)
        ok &= report("off", m.peak_to_peak < 0.15 and abs(m.mean) < 0.05,
                     f"Vpp {m.peak_to_peak:.3f} V, mean {m.mean:+.3f} V")
    return 0 if ok else 1


def info() -> int:
    with Scope() as scope:
        t = scope.transport
        words = struct.unpack(f"<{len(t.unknown_info) // 2}H", t.unknown_info)
        print("0x15E0 words:", [f"0x{w:04X} ({w})" for w in words])
        print("DLL scale word 1 / 1024:", words[1] / 1024 if len(words) > 1 else None)
        print(f"FPGA version: 0x{t.fpga_version:04X}")
    return 0


def levels(volts):
    """(low, high, high fraction) of a two-level signal, edges excluded (5 % of span)."""
    lo, hi = float(volts.min()), float(volts.max())
    mid = (lo + hi) / 2
    high = volts > mid
    span = hi - lo
    top = volts[volts > hi - 0.2 * span]
    bottom = volts[volts < lo + 0.2 * span]
    return float(bottom.mean()), float(top.mean()), float(high.mean())


def sweep(argv, raw_scope: bool = False) -> int:
    """The generator against the set values. With the scope of the application the output
    has the generator trim and the volts correction (stages 135, 140); the limits are set
    from two stage 200 runs (2 x the worst error, not tighter than 1.5 %)."""
    ok = True
    with open_scope(raw_scope) as scope:
        describe(scope)
        # Amplitude (sine 1 kHz): set peak mV, V/div
        for amp, scale in ((100, 0.05), (500, 0.2), (1000, 0.5), (2000, 1.0), (3500, 2.0)):
            setup(scope, 0, 1000.0, amp, 0)
            volts, rate, m = capture_ch1(scope, 0.5e-3, scale, 65536 // 4)
            rms_amp = m.rms * math.sqrt(2)   # sine amplitude from RMS (less noise than peaks)
            err = (rms_amp - amp / 1000) / (amp / 1000) * 100
            limit = AMP_LIMIT_SMALL if amp < 200 else AMP_LIMIT
            ok &= report(f"amp {amp} mV", abs(err) < limit and not m.clipped,
                         f"{scale} V/div: amplitude (RMS x 1.414) {rms_amp:.4f} V ({err:+.2f} %, "
                         f"limit {limit:g} %), Vpp {m.peak_to_peak:.3f}, mean {m.mean:+.4f}, "
                         f"f {m.frequency or 0:.3f}")
        # Offset (sine 1 kHz, 500 mV)
        for off in (-2000, -1000, 0, 1000, 2000):
            setup(scope, 0, 1000.0, 500, off)
            volts, rate, m = capture_ch1(scope, 0.5e-3, 1.0, 16384, off / 1000)
            limit = OFFSET_GAIN * abs(off) / 1000 + OFFSET_ZERO
            ok &= report(f"offset {off:+} mV", abs(m.mean - off / 1000) < limit,
                         f"mean {m.mean:+.4f} V ({(m.mean - off / 1000) * 1000:+.1f} mV, limit "
                         f"{limit * 1000:.0f} mV), amplitude {math.sqrt(2) * float(volts.std()):.4f}")
        # DC (type 4): output = offset
        for off in (-1500, 0, 1500):
            setup(scope, 4, 1000.0, 1000, off)
            volts, rate, m = capture_ch1(scope, 0.5e-3, 0.5, 16384, off / 1000)
            limit = OFFSET_GAIN * abs(off) / 1000 + OFFSET_ZERO
            ok &= report(f"DC {off:+} mV", abs(m.mean - off / 1000) < limit,
                         f"mean {m.mean:+.4f} V ({(m.mean - off / 1000) * 1000:+.1f} mV, limit "
                         f"{limit * 1000:.0f} mV), Vpp {m.peak_to_peak:.3f}")
        # Square: levels, duty, polarity after a rising trigger at t = 0
        for duty in (0.5, 0.3):
            setup(scope, 2, 1000.0, 1000, 0, duty)
            volts, rate, m = capture_ch1(scope, 0.2e-3, 0.5, 16384)
            lo, hi, frac = levels(volts)
            ok &= report(f"square duty {duty}", abs(frac - duty) < 0.03
                         and abs((m.frequency or 0) - 1000) < 1,
                         f"low {lo:+.4f}, high {hi:+.4f} V, high fraction {frac:.3f}, "
                         f"f {m.frequency or 0:.3f}")
        # Ramp (type 1): duty = rising part. Rising fraction from the times of the minimum
        # and the maximum in a smoothed period.
        for duty in (0.5, 0.9):
            setup(scope, 1, 1000.0, 1000, 0, duty)
            volts, rate, m = capture_ch1(scope, 0.2e-3, 0.5, 16384)
            period = int(round(rate / 1000))
            smooth = np.convolve(volts, np.ones(period // 50) / (period // 50), "same")
            part = smooth[period:2 * period]
            rise = ((int(np.argmax(part)) - int(np.argmin(part))) % period) / period
            ok &= report(f"ramp duty {duty}", abs(rise - duty) < 0.05,
                         f"Vpp {m.peak_to_peak:.3f}, rising fraction {rise:.3f}, "
                         f"f {m.frequency or 0:.3f}")
        # Frequency (sine 1000 mV): set Hz, time/div
        cases = [(1.0, 0.2), (10.0, 0.1), (1000.0, 0.5e-3), (100e3, 5e-6), (1e6, 0.5e-6),
                 (5e6, 0.1e-6), (10e6, 50e-9), (25e6, 20e-9)]
        if argv:
            cases = [c for c in cases if c[0] <= float(argv[0])]
        for freq, tdiv in cases:
            setup(scope, 0, freq, 1000, 0)
            time.sleep(0.1 if freq >= 10 else 2.5)
            volts, rate, m = capture_ch1(scope, tdiv, 0.5, 16384 if freq > 10 else 65536)
            f = m.frequency or 0.0
            ok &= report(f"freq {freq:g} Hz", abs(f - freq) / freq < 1e-3
                         and float(volts.std()) * math.sqrt(2) > 0.1,
                         f"measured {f:.6g} Hz ({(f - freq) / freq * 1e6:+.0f} ppm), rate "
                         f"{rate:.4g}, amplitude {math.sqrt(2) * float(volts.std()):.4f} V")
        output_off(scope)
    return 0 if ok else 1


def keep(raw_scope: bool = False) -> int:
    """Does the output stay after close, and after the start-up of a new session?"""
    with open_scope(raw_scope) as scope:
        setup(scope, 0, 1000.0, 1000, 0)
        volts, rate, m = capture_ch1(scope, 0.5e-3, 0.5)
        print(f"on:            amplitude {math.sqrt(2) * float(volts.std()):.4f} V")
    time.sleep(1.0)
    with open_scope(raw_scope) as scope:   # open runs the start-up; no generator command
        volts, rate, m = capture_ch1(scope, 0.5e-3, 0.5)
        print(f"after reopen:  amplitude {math.sqrt(2) * float(volts.std()):.4f} V, "
              f"f {m.frequency or 0:.2f}")
        output_off(scope)
        volts, rate, m = capture_ch1(scope, 0.5e-3, 0.5)
        print(f"after off:     amplitude {math.sqrt(2) * float(volts.std()):.4f} V")
        setup(scope, 0, 1000.0, 1000, 0)
        volts, rate, m = capture_ch1(scope, 0.5e-3, 0.5)
        print(f"on again only: amplitude {math.sqrt(2) * float(volts.std()):.4f} V, "
              f"f {m.frequency or 0:.2f}")
        output_off(scope)
    return 0


def live(raw_scope: bool = False) -> int:
    """Changes while the output is on: frequency, amplitude, wave, duty, then off."""
    ok = True
    with open_scope(raw_scope) as scope:
        setup(scope, 0, 1000.0, 1000, 0)
        steps = [("frequency 2 kHz", (0, 2000.0, 1000, 0, 0.5), 2000.0, 1.0),
                 ("amplitude 0.5 V", (0, 2000.0, 500, 0, 0.5), 2000.0, 0.5),
                 ("wave square", (2, 2000.0, 500, 0, 0.5), 2000.0, 0.5),
                 ("duty 0.25", (2, 2000.0, 500, 0, 0.25), 2000.0, 0.5),
                 ("offset +1 V", (2, 2000.0, 500, 1000, 0.25), 2000.0, 0.5)]
        for name, (kind, f_set, amp_mv, off_mv, duty), freq, amp in steps:
            setup(scope, kind, f_set, amp_mv, off_mv, duty)
            volts, rate, m = capture_ch1(scope, 0.2e-3, 0.5, 16384, off_mv / 1000)
            lo, hi, frac = levels(volts)
            half = math.sqrt(2) * float(volts.std()) if kind == 0 else (hi - lo) / 2
            f = m.frequency or 0.0
            ok &= report(name, abs(f - freq) / freq < 0.002 and abs(half - amp) < 0.1 * amp
                         and (kind != 2 or abs(frac - duty) < 0.03),
                         f"f {f:.2f}, amplitude {half:.3f} V, mean {m.mean:+.3f}, "
                         f"high fraction {frac:.3f}")
        output_off(scope)
        volts, rate, m = capture_ch1(scope, 0.2e-3, 0.5)
        ok &= report("off", m.peak_to_peak < 0.15, f"Vpp {m.peak_to_peak:.3f}")
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    raw_scope = "--raw" in argv
    argv = [a for a in argv if a != "--raw"]
    mode = argv[0] if argv else "sweep"
    if mode == "info":
        return info()
    if mode == "raw":
        return raw()
    if mode == "sweep":
        return sweep(argv[1:], raw_scope)
    if mode == "keep":
        return keep(raw_scope)
    if mode == "live":
        return live(raw_scope)
    print("Unknown mode.")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
