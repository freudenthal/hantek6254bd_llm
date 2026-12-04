"""clipcheck: the "Clipped" flag at the cmd 0x1E stream gains (stage 250, G-19).

Run from the workspace root, with the scope connected:
    uv run --project hantek6254 python -I -B .llm\\instruments\\clipcheck\\clipcheck.py --before
    uv run --project hantek6254 python -I -B .llm\\instruments\\clipcheck\\clipcheck.py [--case A|B] [--two] [--record PATH]
    uv run --project hantek6254 python -I -B .llm\\instruments\\clipcheck\\clipcheck.py --force GAIN [--case A|B]

Bench: Hantek CH1 (probe x1 or a BNC cable) on Gen Out. --two: CH2 on Gen Out too. Inputs
3 and 4 open.

Cases: A = a bare Scope (no user file: the amplitude table ratio on every stream), B = the
scope of the application (scope_factory(): zero trim, gain match, volts correction). Each case
opens the scope once. The generator gives DC +3.0 V, then -3.0 V, then the output is off
(0 V). At 0.5 V/div, +-3 V is 6 divisions: the ADC saturates. For each signal: CH1 at
1 GSa/s (1 ADC input), 500 MSa/s (2 ADC inputs) and 25 MSa/s (4 ADC inputs, control), and
CH1 + CH2 at 500 MSa/s with --two. Auto trigger, depth 4096, DC. One frame is discarded after
each apply().

Printed for each capture: the ADC inputs, the stream gains and offsets that apply() sent,
the predicted limit codes of each stream (out = floor((code x gain + offset) / 1024) for
codes 0 and 255, before any clamp), and for each channel: minimum, maximum, the 3 lowest and
3 highest codes with their counts, the 3 most frequent codes, the minimum and maximum of each
sample phase k mod 4, the frame clip codes (if the product has them), and decode().clipped.

--before: print only (exit 0). Without it: PASS if every +-3 V capture is clipped and every
0 V capture is not. --record PATH: save the CH1 1 GSa/s +3.0 V frame of the last case as a
record, load it with Record.load(), and check that it shows "Clipped".

--force GAIN: CH1 at 1 GSa/s and 25 MSa/s; after apply() one cmd 0x1E with GAIN on all 4
streams (a volatile command, not an EEPROM write). The next apply() sends the scope's own
gains again. Use it for a gain that this unit's table does not give (for example below 1024).
PASS/FAIL as above; with --before, print only.

The generator output is switched off at the end, also after an error.
Exit code 0 = PASS, 1 = FAIL.
"""

import argparse
import json
import struct
import sys

sys.dont_write_bytecode = True

import time  # noqa: E402
from collections import Counter  # noqa: E402

import numpy as np  # noqa: E402

from hantek6254.acquisition.decode import decode  # noqa: E402
from hantek6254.analysis.records import Record  # noqa: E402
from hantek6254.device import GeneratorSettings, Scope, Settings, Trigger  # noqa: E402
from hantek6254.device.calibration import gain_packet  # noqa: E402
from hantek6254.gui.app import scope_factory  # noqa: E402

VOLTS_PER_DIV = 0.5
DEPTH = 4096
SETTLE_S = 0.5
SIGNALS = (("+3.0 V", 3.0, True), ("-3.0 V", -3.0, True), ("0 V (off)", 0.0, False))
TRIGGER = Trigger(source=0, level=128, auto=True)


def rates(two):
    cases = [("CH1 1 GSa/s", 1e9, (0,)), ("CH1 500 MSa/s", 5e8, (0,)),
             ("CH1 25 MSa/s", 25e6, (0,))]
    if two:
        cases.append(("CH1+CH2 500 MSa/s", 5e8, (0, 1)))
    return cases


def offsets(gains):
    raw = struct.unpack("<H4H4I", gain_packet(gains))[5:]
    return tuple(v - (1 << 25) if v & (1 << 24) else v for v in raw)


def limits(gains):
    """Predicted out codes for ADC codes 0 and 255 of each stream, before a clamp."""
    return tuple(((0 * g + o) // 1024, (255 * g + o) // 1024)
                 for g, o in zip(gains, offsets(gains)))


def code_report(codes):
    count = Counter(codes.tolist())
    values = sorted(count)
    return {
        "min": int(codes.min()), "max": int(codes.max()),
        "low3": [(v, count[v]) for v in values[:3]],
        "high3": [(v, count[v]) for v in values[-3:]],
        "top3": count.most_common(3),
        "phase_min_max": [(int(codes[p::4].min()), int(codes[p::4].max())) for p in range(4)],
    }


def capture(scope, settings, force=None):
    scope.apply(settings)
    if force is not None:
        scope._cmd(gain_packet((force,) * 4))
        scope._gains = (force,) * 4     # the next apply() sends the real gains again
    scope.capture(TRIGGER)          # discarded
    return scope.capture(TRIGGER)


def run_case(name, factory, two, record_path, out, force=None):
    results = []
    record_frame = None
    scope = factory()
    scope.open()
    try:
        print(f"== Case {name}: device {scope.device_id}")
        for label, volts, saturated in SIGNALS:
            scope.set_generator(GeneratorSettings("dc", offset=volts, enabled=volts != 0.0))
            time.sleep(SETTLE_S)
            modes = rates(two) if force is None else [rates(False)[0], rates(False)[2]]
            for rate_label, rate, channels in modes:
                settings = Settings((VOLTS_PER_DIV,) * 4, ("DC",) * 4, rate, DEPTH, channels)
                frame = capture(scope, settings, force)
                if force is not None:
                    rate_label += f" force {force}"
                wave = decode(frame)
                gains = tuple(scope._gains)
                entry = {"case": name, "signal": label, "mode": rate_label,
                         "rate": frame.rate, "adc_inputs": scope.adc_inputs,
                         "gains": gains, "offsets": offsets(gains),
                         "predicted": limits(gains), "saturated": saturated,
                         "clip_codes": getattr(frame, "clip_codes", None), "channels": []}
                for ch, data, clipped in zip(frame.channels, frame.data, wave.clipped):
                    report = code_report(np.frombuffer(data, dtype=np.uint8))
                    report.update(channel=ch + 1, clipped=bool(clipped))
                    entry["channels"].append(report)
                results.append(entry)
                print_entry(entry)
                if saturated and volts > 0 and rate == 1e9 and channels == (0,):
                    record_frame = frame
    finally:
        try:
            scope.set_generator(GeneratorSettings())
        finally:
            scope.close()
    if record_path and record_frame is not None:
        out["record"] = check_record(record_frame, record_path)
    return results


def print_entry(e):
    print(f"-- {e['case']} {e['signal']:9} {e['mode']:18} rate {e['rate']:g} "
          f"ADC inputs {e['adc_inputs']}")
    print(f"   gains {e['gains']} offsets {e['offsets']} predicted {e['predicted']}"
          + (f" clip_codes {e['clip_codes']}" if e["clip_codes"] is not None else ""))
    for c in e["channels"]:
        print(f"   CH{c['channel']} min {c['min']} max {c['max']} low3 {c['low3']} "
              f"high3 {c['high3']} top3 {c['top3']}")
        print(f"       phases {c['phase_min_max']} clipped {c['clipped']}")


def check_record(frame, path):
    record = Record.from_frame(frame, (1.0,) * 4, TRIGGER, 0.0, frame.depth / frame.rate / 10)
    record.save(path)
    loaded = Record.load(path)
    with open(path, encoding="utf-8") as f:
        keys = sorted(json.load(f))
    clipped = loaded.waveform().clipped
    print(f"== Record {path}: keys {keys}; loaded clipped {clipped}")
    return {"path": str(path), "keys": keys, "clipped": list(clipped)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", action="store_true")
    parser.add_argument("--case", choices=("A", "B"))
    parser.add_argument("--two", action="store_true")
    parser.add_argument("--record")
    parser.add_argument("--force", type=int)
    args = parser.parse_args()
    cases = {"A": Scope, "B": scope_factory()}
    names = [args.case] if args.case else ["A", "B"]
    out = {}
    results = []
    for name in names:
        results += run_case(name, cases[name], args.two, args.record, out, args.force)
    if args.before:
        print("Done (--before: no PASS/FAIL).")
        return 0
    bad = [f"{e['case']} {e['signal']} {e['mode']} CH{c['channel']}"
           for e in results for c in e["channels"] if c["clipped"] != e["saturated"]]
    if args.record:
        rec = out.get("record")
        if rec is None or not rec["clipped"][0]:
            bad.append("record: no Clipped after load")
    for item in bad:
        print("FAIL", item)
    print("PASS" if not bad else f"FAIL ({len(bad)})")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
