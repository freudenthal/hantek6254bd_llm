r"""gain: the volts correction file of the application (stage 135).

    crosscheck.py export [--exclude N]   writes %LOCALAPPDATA%\hantek6254\volts-cal.json
                                         (no USB)
    crosscheck.py gaincheck [--exclude N] [--keep] [--small [--coarse C]]
                                         Hantek volts (product decode() with the file)
                                         against the meter

Stage 145: `--small` runs 2, 5, 10 mV/div only, levels centred on the screen centre (a
capture at node 0 V gives it), 7 up then the same 7 down (`direction` column; fits for
both, up, down). It writes `gaincheck-small.csv`; `--keep` copies it to
`data/gaincheck-small-run<N>.csv`. `--coarse C` sends coarse gain code C at 2 mV/div for
the session (no product change) and refuses `--keep`. `export` takes 2, 5 mV/div from the
kept small runs when one exists; `export --exclude N` leaves out the 2, 5 mV/div factors of
channel N.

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
SMALL = "--small" in sys.argv
"""Stage 145: 2, 5, 10 mV/div only (10 mV/div is the reference), levels centred on the
screen centre that a capture at node 0 V gives, 7 up then the same 7 down."""
SMALL_RANGES = (0.002, 0.005, 0.01)
COARSE = next((int(sys.argv[i + 1]) for i, a in enumerate(sys.argv[:-1]) if a == "--coarse"),
              None)
"""Stage 145: the coarse gain code sent at 2 mV/div instead of `timing.GAINS[0]` (13)."""
SMALL_NAME = GAINCHECK + "-small"
SMALL_SETTLE, SMALL_SKIP = 3.0, 5
"""s and meter readings skipped after a level change with `--small`. Stage 145 run 1: with
0.3 s and 2, the meter read 3.90 / 4.65 mV for one level (up / down; Hantek codes the same
within 0.5 code): the meter lags at mV levels."""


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


def small_levels(scope, gain: float, offset: float) -> dict[float, list[float]]:
    """Stage 145: node levels of each small range, centre +- 3.5 div. The centre is the node
    voltage at the screen centre: minus the median Hantek volts at node 0 V (about +5.5 mV,
    G-15). 7 levels up, then the same 7 down."""
    hantek_generator(scope, "dc", offset=(0.0 - offset) / gain)
    time.sleep(SETTLE)
    chans = [c for c in range(4) if c not in EXCLUDE]
    levels = {}
    for rng in SMALL_RANGES:
        _, volts, _, _ = capture_means(scope, rng, chans)
        centre = -float(np.median(volts))
        up = [float(v) for v in np.linspace(centre - 3.5 * rng, centre + 3.5 * rng, LEVELS)]
        levels[rng] = up + up[::-1]
        say(f"  {rng:g} V/div: Hantek {-centre * 1e3:+.2f} mV at node 0 V; levels "
            f"{up[0] * 1e3:+.2f} to {up[-1] * 1e3:+.2f} mV, up then down")
    return levels


def cmd_gaincheck() -> int:
    if COARSE is not None and (KEEP or not SMALL):
        raise SystemExit("--coarse needs --small and refuses --keep (stage 145).")

    def body(dev, scope, results):
        path = default_volts_path()
        scope.volts_cal = VoltsCal.load(path, scope.device_id)
        say(f"volts correction {path.name}: {len(scope.volts_cal)} factors "
            f"({scope.volts_cal.reference or 'no file'})")
        if COARSE is not None:
            import hantek6254.device.scope as scope_module
            scope_module.GAINS = (COARSE,) + tuple(scope_module.GAINS[1:])
            say(f"coarse gain code at 2 mV/div: {COARSE} (this session only)")
        gain, offset = generator_line()
        fid = enter_meter(dev)
        rows, t0 = [], time.monotonic()
        name_out = SMALL_NAME if SMALL else GAINCHECK
        try:
            if SMALL:
                plan = small_levels(scope, gain, offset)
            else:
                plan = {rng: node_levels(rng) for rng in RANGES}
            for rng, targets in plan.items():
                for i, target in enumerate(targets):
                    hantek_generator(scope, "dc", offset=(target - offset) / gain)
                    time.sleep(SMALL_SETTLE if SMALL else SETTLE)
                    caps = {}
                    for name, chans in CHANNEL_SETS.items():
                        if rng in SET_RANGES[name] and (name == "1234" or not SMALL):
                            caps[name] = capture_means(scope, rng, chans)
                    ref = None
                    if SMALL and rng != SMALL_RANGES[-1]:
                        ref = capture_means(scope, SMALL_RANGES[-1], CHANNEL_SETS["1234"])[1]
                    values = meter_readings(dev, METER_COUNT, fid,
                                            skip=SMALL_SKIP if SMALL else 2)
                    meter = float(np.median(values))
                    for name, (codes, volts, clipped, gains) in caps.items():
                        for j, ch in enumerate(CHANNEL_SETS[name]):
                            row = {"set": name, "range_v_div": rng, "target_v": target,
                                   "meter_v": meter, "ch": ch + 1, "code": codes[j],
                                   "volts": volts[j], "clipped": bool(clipped[j]),
                                   "factor_in_file": gains[ch]}
                            if SMALL:
                                row["direction"] = "up" if i < LEVELS else "down"
                                row["meter_spread_v"] = float(np.ptp(values))
                                if ref is not None:
                                    row["ref_v"] = float(ref[ch])
                            rows.append(row)
                say(f"  {rng:g} V/div done [{time.monotonic() - t0:.0f} s]")
        finally:
            if rows:
                write_csv(name_out + "-points", rows)
        fits = gain_fits(rows, scope.volts_cal, results)
        write_csv(name_out, fits)
        if KEEP:
            keep_run(name=name_out)

    return session(body)


def keep_run(data=DATA, out=OUT, name=GAINCHECK) -> tuple:
    """Copy the last complete run (`<name>.csv`, `<name>-points.csv` in `out`) to
    `data/<name>-run<N>.csv` and `data/raw/<name>-points-run<N>.csv`, N = 1 + the highest
    run number in `data`. Return the two new paths. `name`: `gaincheck` or
    `gaincheck-small` (stage 145)."""
    numbers = [int(m.group(1)) for p in data.glob(f"{name}-run*.csv")
               if (m := re.fullmatch(rf"{re.escape(name)}-run(\d+)\.csv", p.name))]
    n = 1 + max(numbers, default=0)
    fits = data / f"{name}-run{n}.csv"
    points = data / "raw" / f"{name}-points-run{n}.csv"
    if fits.exists() or points.exists():
        raise SystemExit(f"{fits.name} or {points.name} exists: not overwritten.")
    points.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(out / f"{name}.csv", fits)
    shutil.copyfile(out / f"{name}-points.csv", points)
    for p in (fits, points):
        say(f"kept {p.relative_to(ROOT) if p.is_relative_to(ROOT) else p}")
    return fits, points


def gain_fits(rows, cal: VoltsCal, results) -> list[dict]:
    fits = []
    worst = {"fine": (0.0, ""), "coarse": (0.0, "")}
    split = any("direction" in r for r in rows)
    for name in CHANNEL_SETS:
        for rng in [v for v in SET_RANGES[name] if any(r["range_v_div"] == v
                                                       and r["set"] == name for r in rows)]:
            for ch in CHANNEL_SETS[name]:
                for direction in (("both", "up", "down") if split else ("both",)):
                    pts = [r for r in rows if r["set"] == name and r["range_v_div"] == rng
                           and r["ch"] == ch + 1 and not r["clipped"]
                           and direction in ("both", r.get("direction"))]
                    if len(pts) < 4:
                        say(f"  {name} {rng:g} V/div CH{ch + 1} {direction}: {len(pts)} "
                            f"points (too few)")
                        continue
                    meter = [r["meter_v"] for r in pts]
                    zero, slope, res = fit_line(meter, [r["code"] for r in pts])
                    raw = (1 / slope) / (rng / CODES_PER_DIV)
                    vz, vslope, vres = fit_line(meter, [r["volts"] for r in pts])
                    in_file = (ch, RANGES.index(rng)) in cal.factors
                    error = (vslope - 1) * 100
                    fit = {"set": name, "range_v_div": rng, "ch": ch + 1,
                           "points": len(pts), "raw_factor": raw,
                           "raw_error_pct": (1 / raw - 1) * 100,
                           "zero_code": zero, "max_residual_code": float(np.abs(res).max()),
                           "factor_in_file": cal.factor(ch, rng), "in_file": in_file,
                           "corrected_error_pct": error, "zero_v": vz}
                    if split:
                        fit["direction"] = direction
                    if all("ref_v" in r for r in pts):
                        # transfer: codes against the same channel at 10 mV/div (corrected)
                        _, rslope, rres = fit_line([r["ref_v"] for r in pts],
                                                   [r["code"] for r in pts])
                        fit["raw_factor_ref"] = (1 / rslope) / (rng / CODES_PER_DIV)
                        fit["max_residual_ref_code"] = float(np.abs(rres).max())
                    fits.append(fit)
                    if in_file and ch not in EXCLUDE and direction == "both":
                        kind = "fine" if rng in FINE else "coarse"
                        if abs(error) > abs(worst[kind][0]):
                            worst[kind] = (error, f"set {name} {rng:g} V/div CH{ch + 1}")
    say(f"{'set':>4} {'V/div':>6} {'CH':>2} {'dir':>4} {'raw factor':>10} {'file':>7} "
        f"{'error %':>8} {'zero mV':>8} {'res code':>8} {'ref fact':>8} {'ref res':>7}")
    for f in fits:
        ref = (f"{f['raw_factor_ref']:>8.4f} {f['max_residual_ref_code']:>7.2f}"
               if "raw_factor_ref" in f else "")
        say(f"{f['set']:>4} {f['range_v_div']:>6g} {f['ch']:>2} {f.get('direction', ''):>4} "
            f"{f['raw_factor']:>10.4f} {f['factor_in_file']:>7.4f} "
            f"{f['corrected_error_pct']:>+8.2f} {f['zero_v'] * 1e3:>+8.2f} "
            f"{f['max_residual_code']:>8.2f} {ref}")
    for kind, limit, text in (("fine", LIMIT_FINE, "0.01-2 V/div"),
                              ("coarse", LIMIT_COARSE, "2, 5 mV/div and 5, 10 V/div")):
        n = sum(1 for f in fits if f["in_file"] and f["ch"] - 1 not in EXCLUDE
                and f.get("direction", "both") == "both"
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


def run_names(paths) -> str:
    """`gaincheck-run1..3` for contiguous run numbers, else `gaincheck-run1, 3`."""
    if not paths:
        return "no runs"
    stem = re.sub(r"\d+$", "", paths[0].stem)
    nums = sorted(int(re.search(r"(\d+)$", p.stem).group(1)) for p in paths)
    if nums == list(range(nums[0], nums[-1] + 1)) and len(nums) > 1:
        return f"{stem}{nums[0]}..{nums[-1]}"
    return stem + ", ".join(str(n) for n in nums)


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
    small = sorted(DATA.glob(f"{SMALL_NAME}-run*.csv"))
    if small:
        for rng in SMALL_RANGES[:2]:
            for ch in range(4):
                values.pop((ch, rng), None)
    for path in small:
        with path.open(encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f)
                    if r["set"] == "1234" and r.get("direction", "both") == "both"]
        ok = healthy(rows, stage130)
        say(f"  {path.name}: " + (", ".join(f"CH{ch + 1} not used" for ch in range(4)
                                            if (ch, "low") not in ok) or "all channels used"))
        for r in rows:
            rng, ch = float(r["range_v_div"]), int(r["ch"]) - 1
            if rng in SMALL_RANGES[:2] and (ch, "low") in ok and int(r["points"]) >= 4:
                # the transfer factor (against 10 mV/div) when the run has it: the meter
                # error (+-0.3 mV) is 4-6 codes at 2 mV/div (stage 145)
                values.setdefault((ch, rng), []).append(
                    float(r.get("raw_factor_ref") or r["raw_factor"]))
    for ch in EXCLUDE:
        for rng in SMALL_RANGES[:2]:
            if values.pop((ch, rng), None):
                say(f"  CH{ch + 1} {rng:g} V/div left out (--exclude)")
    cal = VoltsCal(device=device)
    for (ch, rng), vals in sorted(values.items()):
        try:
            cal.set(ch, rng, float(np.mean(vals)))
        except CalibrationError as exc:
            say(f"  skipped: {exc}")
    if small:
        left = (f" ({', '.join(f'CH{c + 1}' for c in sorted(EXCLUDE))} left out)"
                if EXCLUDE else "")
        cal.reference = (f"FNIRSI 2C53T meter (+-0.5 %): 0.01-10 V/div: stage 130 dc and "
                         f"{run_names(runs)}; 2, 5 mV/div: {run_names(small)}{left}, "
                         f"{time.strftime('%Y-%m-%d')}")
    else:
        cal.reference = (f"FNIRSI 2C53T meter (+-0.5 %): mean of stage 130 dc (0.01-2 V/div) "
                         f"and {used} stage 135 gaincheck runs, {time.strftime('%Y-%m-%d')}")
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
