r"""gain: the volts correction file of the application (stage 135).

    crosscheck.py export            writes %LOCALAPPDATA%\hantek6254\volts-cal.json (no USB)
    crosscheck.py gaincheck [--keep] Hantek volts (product decode() with the file) against
                                    the meter

`export` takes the factors of 0.01-2 V/div from `data/dc-fit.csv` (stage 130 `dc`) and the
raw factors of the kept runs `data/gaincheck-run*.csv`; the other ranges come from the kept
runs only. `gaincheck` writes `gaincheck.csv` and `gaincheck-points.csv` to scratch. Only
`--keep` copies a complete run to `data/` as the next `gaincheck-run<N>.csv` (an `export`
input) and `data/raw/gaincheck-points-run<N>.csv` (stage 138). An existing file is copied
to `volts-cal.json.bak` first. The device string comes from the gain match file.

`gaincheck` uses the FNIRSI meter only (meter mode). Node levels within -1.8 to +2.6 V (the
meter mode does not load the node there) and +-3.5 div; the generator set value is
corrected with the stage 130 sweep fit, so that 0 V is on the screen at 2 mV/div.
"""

from __future__ import annotations

import csv
import json
import re
import shutil
import sys
import time

import numpy as np

from bench import (DATA, ROOT, UNLOADED, OUT, SETTLE, check, enter_meter, fit_line, hantek_generator,
                   load_fits, say, session, write_csv, meter_readings)
from hantek6254.acquisition.decode import CENTER, CODES_PER_DIV, decode
from hantek6254.device.calibration import (CalibrationError, VoltsCal, default_gain_path,
                                           default_volts_path)
from hantek6254.device.scope import Settings, Trigger
from hantek6254.device.timing import RANGES

GAINCHECK = "gaincheck"
CHANNEL_SETS = {"1234": (0, 1, 2, 3), "1": (0,), "12": (0, 1)}
SET_RANGES = {"1234": RANGES, "1": (0.01, 0.2, 2.0), "12": (0.01, 0.2, 2.0)}
FINE = (0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0)   # measured by stage 130 `dc`
LIMIT_FINE, LIMIT_COARSE = 0.5, 1.5     # % : 0.01-2 V/div; 2, 5 mV/div and 5, 10 V/div
LEVELS = 7
EXCLUDE = {int(a) - 1 for i, a in enumerate(sys.argv) if i and sys.argv[i - 1] == "--exclude"}
"""Channels (1-4 on the command line) left out of the checks: stage 135, CH3 (G-14)."""
METER_COUNT = 10
KEEP = "--keep" in sys.argv


def generator_line() -> tuple[float, float]:
    """(gain, offset) of the generator DC output from the stage 130 sweep."""
    for r in load_fits():
        if r["unit"] == "hantek-gen" and r["what"] == "sweep":
            return r["slope"], r["intercept_v"]
    raise SystemExit("dc-fit.csv has no generator sweep row (run `crosscheck dcfit`).")


def node_levels(volts_per_div: float) -> list[float]:
    lo, hi = max(-3.5 * volts_per_div, UNLOADED[0]), min(3.5 * volts_per_div, UNLOADED[1])
    return [float(v) for v in np.linspace(lo, hi, LEVELS)]


def capture_means(scope, volts_per_div: float, channels, count=4):
    """Mean code and mean decoded volts of each enabled channel, and a clipped flag."""
    settings = Settings(ranges=(volts_per_div,) * 4, coupling=("DC",) * 4, rate=1e6,
                        depth=16384, channels=tuple(channels))
    scope.apply(settings)
    trigger = Trigger(channels[0], False, CENTER, True)
    scope.capture(trigger)
    codes, volts, clipped = [], [], np.zeros(len(channels), bool)
    for _ in range(count):
        frame = scope.capture(trigger)
        raw = np.array([np.frombuffer(d, np.uint8) for d in frame.data], float)
        codes.append(raw.mean(axis=1))
        volts.append([v.mean() for v in decode(frame).volts])
        clipped |= ((raw <= 0) | (raw >= 255)).any(axis=1)
    return np.mean(codes, axis=0), np.mean(volts, axis=0), clipped, frame.gains


def cmd_gaincheck() -> int:
    def body(dev, scope, results):
        path = default_volts_path()
        scope.volts_cal = VoltsCal.load(path, scope.device_id)
        say(f"volts correction {path.name}: {len(scope.volts_cal)} factors "
            f"({scope.volts_cal.reference or 'no file'})")
        gain, offset = generator_line()
        fid = enter_meter(dev)
        rows, t0 = [], time.monotonic()
        try:
            for rng in RANGES:
                for target in node_levels(rng):
                    hantek_generator(scope, "dc", offset=(target - offset) / gain)
                    time.sleep(SETTLE)
                    caps = {}
                    for name, chans in CHANNEL_SETS.items():
                        if rng in SET_RANGES[name]:
                            caps[name] = capture_means(scope, rng, chans)
                    meter = float(np.median(meter_readings(dev, METER_COUNT, fid)))
                    for name, (codes, volts, clipped, gains) in caps.items():
                        for i, ch in enumerate(CHANNEL_SETS[name]):
                            rows.append({"set": name, "range_v_div": rng, "target_v": target,
                                         "meter_v": meter, "ch": ch + 1, "code": codes[i],
                                         "volts": volts[i], "clipped": bool(clipped[i]),
                                         "factor_in_file": gains[ch]})
                say(f"  {rng:g} V/div done [{time.monotonic() - t0:.0f} s]")
        finally:
            if rows:
                write_csv(GAINCHECK + "-points", rows)
        fits = gain_fits(rows, scope.volts_cal, results)
        write_csv(GAINCHECK, fits)
        if KEEP:
            keep_run()

    return session(body)


def keep_run(data=DATA, out=OUT) -> tuple:
    """Copy the last complete run (`gaincheck.csv`, `gaincheck-points.csv` in `out`) to
    `data/gaincheck-run<N>.csv` and `data/raw/gaincheck-points-run<N>.csv`, N = 1 + the
    highest run number in `data`. Return the two new paths."""
    numbers = [int(m.group(1)) for p in data.glob(f"{GAINCHECK}-run*.csv")
               if (m := re.fullmatch(rf"{GAINCHECK}-run(\d+)\.csv", p.name))]
    n = 1 + max(numbers, default=0)
    fits = data / f"{GAINCHECK}-run{n}.csv"
    points = data / "raw" / f"{GAINCHECK}-points-run{n}.csv"
    if fits.exists() or points.exists():
        raise SystemExit(f"{fits.name} or {points.name} exists: not overwritten.")
    points.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(out / f"{GAINCHECK}.csv", fits)
    shutil.copyfile(out / f"{GAINCHECK}-points.csv", points)
    for p in (fits, points):
        say(f"kept {p.relative_to(ROOT) if p.is_relative_to(ROOT) else p}")
    return fits, points


def gain_fits(rows, cal: VoltsCal, results) -> list[dict]:
    fits = []
    worst = {"fine": (0.0, ""), "coarse": (0.0, "")}
    for name in CHANNEL_SETS:
        for rng in SET_RANGES[name]:
            for ch in CHANNEL_SETS[name]:
                pts = [r for r in rows if r["set"] == name and r["range_v_div"] == rng
                       and r["ch"] == ch + 1 and not r["clipped"]]
                if len(pts) < 4:
                    say(f"  {name} {rng:g} V/div CH{ch + 1}: {len(pts)} points (too few)")
                    continue
                meter = [r["meter_v"] for r in pts]
                zero, slope, res = fit_line(meter, [r["code"] for r in pts])
                raw = (1 / slope) / (rng / CODES_PER_DIV)
                vz, vslope, vres = fit_line(meter, [r["volts"] for r in pts])
                in_file = (ch, RANGES.index(rng)) in cal.factors
                error = (vslope - 1) * 100
                fits.append({"set": name, "range_v_div": rng, "ch": ch + 1,
                             "points": len(pts), "raw_factor": raw,
                             "raw_error_pct": (1 / raw - 1) * 100,
                             "zero_code": zero, "max_residual_code": float(np.abs(res).max()),
                             "factor_in_file": cal.factor(ch, rng), "in_file": in_file,
                             "corrected_error_pct": error, "zero_v": vz})
                if in_file and ch not in EXCLUDE:
                    kind = "fine" if rng in FINE else "coarse"
                    if abs(error) > abs(worst[kind][0]):
                        worst[kind] = (error, f"set {name} {rng:g} V/div CH{ch + 1}")
    say(f"{'set':>4} {'V/div':>6} {'CH':>2} {'raw factor':>10} {'file':>7} {'error %':>8} "
        f"{'zero mV':>8} {'res code':>8}")
    for f in fits:
        say(f"{f['set']:>4} {f['range_v_div']:>6g} {f['ch']:>2} {f['raw_factor']:>10.4f} "
            f"{f['factor_in_file']:>7.4f} {f['corrected_error_pct']:>+8.2f} "
            f"{f['zero_v'] * 1e3:>+8.2f} {f['max_residual_code']:>8.2f}")
    for kind, limit, text in (("fine", LIMIT_FINE, "0.01-2 V/div"),
                              ("coarse", LIMIT_COARSE, "2, 5 mV/div and 5, 10 V/div")):
        n = sum(1 for f in fits if f["in_file"] and f["ch"] - 1 not in EXCLUDE
                and (f["range_v_div"] in FINE) == (kind == "fine"))
        error, where = worst[kind]
        if n == 0:
            say(f"INFO  {text}: no factor in the file (raw factors only; run `export` again)")
            continue
        check(results, f"corrected volts within +-{limit} % of the meter, {text} "
              f"({n} channel-ranges in the file)", n > 0 and abs(error) <= limit,
              f"worst {error:+.2f} % ({where})"
              + (f"; not checked: {', '.join(f'CH{c + 1}' for c in sorted(EXCLUDE))}"
                 if EXCLUDE else ""))
    return fits


def relay_group(volts_per_div: float) -> str:
    """The input path of a range: "low" (direct, <= 1 V/div) or "high" (attenuator)."""
    return "low" if volts_per_div <= 1.0 else "high"


def healthy(rows, stage130: dict) -> set[tuple[int, str]]:
    """(channel, relay group) of a gaincheck run whose 0.01-2 V/div raw factors are within
    LIMIT_COARSE % of stage 130 with residuals <= 2 codes. Stage 135: the CH3 low path gave
    1/10 to 1 (a bad relay contact, G-14)."""
    ok = {(ch, g) for ch in range(4) for g in ("low", "high")}
    for r in rows:
        rng, ch = float(r["range_v_div"]), int(r["ch"]) - 1
        if rng not in FINE:
            continue
        ref = stage130[(ch, rng)]
        if (abs(float(r["raw_factor"]) / ref - 1) * 100 > LIMIT_COARSE
                or float(r["max_residual_code"]) > 2.0):
            ok.discard((ch, relay_group(rng)))
    return ok


def cmd_export() -> int:
    """Factor = mean of stage 130 `dc` (0.01-2 V/div) and the raw factors of each healthy
    kept gaincheck run (`data/gaincheck-run*.csv`, set 1234). Other ranges: mean of the
    healthy runs."""
    gain_file = default_gain_path()
    try:
        device = json.loads(gain_file.read_text(encoding="utf-8"))["device"]
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(f"No device string: {gain_file} ({exc}).") from exc
    stage130 = {}
    for r in load_fits():
        if r["unit"] == "hantek" and r["what"].startswith("CH"):
            stage130[(int(r["what"][2:]) - 1, r["range_v_div"])] = 1 + r["gain_error_pct"] / 100
    values = {k: [v] for k, v in stage130.items()}
    runs = sorted(DATA.glob(f"{GAINCHECK}-run*.csv"))
    used = 0
    for path in runs:
        with path.open(encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if r["set"] == "1234"]
        ok = healthy(rows, stage130)
        bad = sorted({(ch, g) for ch in range(4) for g in ("low", "high")} - ok)
        say(f"  {path.name}: " + (", ".join(f"CH{ch + 1} {g} path not used" for ch, g in bad)
                                  or "all channels used"))
        for r in rows:
            rng, ch = float(r["range_v_div"]), int(r["ch"]) - 1
            if (ch, relay_group(rng)) in ok and int(r["points"]) >= 4:
                values.setdefault((ch, rng), []).append(float(r["raw_factor"]))
        used += 1
    cal = VoltsCal(device=device)
    for (ch, rng), vals in sorted(values.items()):
        try:
            cal.set(ch, rng, float(np.mean(vals)))
        except CalibrationError as exc:
            say(f"  skipped: {exc}")
    cal.reference = (f"FNIRSI 2C53T meter (+-0.5 %): mean of stage 130 dc (0.01-2 V/div) and "
                     f"{used} stage 135 gaincheck runs, {time.strftime('%Y-%m-%d')}")
    path = default_volts_path()
    if path.is_file():
        shutil.copyfile(path, path.with_name(path.name + ".bak"))
        say(f"copied the old file to {path.name}.bak")
    cal.save(path)
    say(f"wrote {path} ({len(cal)} factors, device {device!r})")
    say(f"  {cal.reference}")
    for ch in range(4):
        say(f"  CH{ch + 1}: " + " ".join(
            f"{v:g}:{cal.factor(ch, v):.4f}({len(values.get((ch, v), []))})" for v in RANGES))
    return 0
