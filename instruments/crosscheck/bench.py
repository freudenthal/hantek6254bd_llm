r"""bench: helpers of the crosscheck instrument (stage 130; split from crosscheck.py in
stage 135, 40 KB cap).

Output files, the Hantek scope, the FNIRSI 2C53T, restore and session, the fits of `dc`, and
signal analysis. The subcommands are in crosscheck.py. See handoff.md.
"""

from __future__ import annotations

import csv
import dataclasses
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]          # the workspace root (hantek\)
FNIRSI = ROOT.parent / "fnirsi"
OUT = ROOT / ".llm" / "scratch" / "crosscheck"       # all output files
DATA = Path(__file__).resolve().parent / "data"     # frozen inputs (stage 138)
BEFORE = DATA / "fnirsi-before.json"

# Reference §20: append (not insert), so that the hantek6254 packages come first.
sys.path.append(str(FNIRSI / "OpenScope-2C53T" / "tools" / "openscope_host"))
sys.path.append(str(FNIRSI / "venvs" / "openscope" / "Lib" / "site-packages"))

from openscope.device import Device, Nak  # noqa: E402
from openscope import proto  # noqa: E402

from hantek6254.acquisition.decode import CENTER, CODES_PER_DIV  # noqa: E402
from hantek6254.device.calibration import default_gain_path, default_trim_path  # noqa: E402
from hantek6254.device.generator import GeneratorSettings  # noqa: E402
from hantek6254.device.scope import Scope, Settings, Trigger  # noqa: E402

HANTEK_RANGES = (0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0)
LEVEL_LIMIT = 2.0               # V. Below -2.5 V the output is not stable (stage 130)
UNLOADED = (-1.8, 2.6)          # V: the FNIRSI meter mode does not load the node here
GEN_SWEEP = [round(v, 1) for v in np.arange(-3.4, 3.41, 0.2)]   # generator transfer sweep
SETTLE = 0.3                    # s after a generator change
DC_FUNCTION = "dc-voltage"
QUICK = "--quick" in sys.argv     # smoke run: few levels and ranges
RESUME = "--resume" in sys.argv   # dc: run the FNIRSI part of pass S again only
DC_NAME = "dc-quick" if QUICK else "dc"   # a smoke run does not replace the results
FNIRSI_TOP, FNIRSI_BOTTOM = 226, 1   # counts: range 0 stops at 227 (stage 130), not 255


# Output

def write_csv(name: str, rows: list[dict]) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.csv"
    keys: list[str] = []
    for row in rows:
        keys += [k for k in row if k not in keys]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, keys)
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {path.relative_to(ROOT)} ({len(rows)} rows)", flush=True)
    return path


def write_rows(name: str, rows: list[dict]) -> None:
    (OUT / f"{name}.json").write_text(json.dumps(rows, default=lambda o: o.item()),
                                      encoding="utf-8")


def read_rows(name: str) -> list[dict]:
    """The rows of `name`.json from OUT; if it is absent, from data/raw/ (stage 138)."""
    path = OUT / f"{name}.json"
    if not path.is_file():
        path = DATA / "raw" / f"{name}.json"
    say(f"read {path.relative_to(ROOT)}")
    return json.loads(path.read_text(encoding="utf-8"))


def say(text: str) -> None:
    print(text, flush=True)


def check(results: list, name: str, ok: bool, detail: str = "") -> bool:
    results.append(bool(ok))
    say(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")
    return ok


def fit_line(x, y):
    """y = a + b x by least squares. Return (a, b, residuals)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    b, a = np.polyfit(x, y, 1)
    return float(a), float(b), y - (a + b * x)


# Hantek

def open_hantek() -> Scope:
    """The scope with the zero trim and gain match files that the GUI uses: zero trim and
    gain match only; no volts correction or generator trim (raw codes)."""
    scope = Scope(zero_trim_path=default_trim_path(), gain_match_path=default_gain_path())
    scope.open()
    return scope


def hantek_generator(scope: Scope, wave="dc", frequency=1000.0, amplitude=0.0, offset=0.0,
                     duty=0.5, enabled=True) -> None:
    scope.set_generator(GeneratorSettings(wave, frequency, amplitude, round(offset, 3), duty,
                                          enabled))


def hantek_off(scope: Scope) -> None:
    g = scope.generator or GeneratorSettings()
    scope.set_generator(dataclasses.replace(g, enabled=False))


def hantek_frames(scope: Scope, ranges, channels=(0, 1, 2, 3), rate=1e6, depth=16384,
                  count=4) -> list[np.ndarray]:
    """Apply, discard one capture, and return `count` captures as code arrays
    (shape channels x depth)."""
    settings = Settings(ranges=tuple(ranges), coupling=("DC",) * 4, rate=rate, depth=depth,
                        channels=tuple(channels))
    scope.apply(settings)
    trigger = Trigger(channels[0], False, CENTER, True)
    scope.capture(trigger)
    frames = []
    for _ in range(count):
        frame = scope.capture(trigger)
        frames.append(np.array([np.frombuffer(d, np.uint8) for d in frame.data], float))
    return frames


def hantek_codes(scope: Scope, volts_per_div: float, count=4):
    """Mean code, sample standard deviation, and clipped flag of CH1-CH4."""
    frames = np.stack(hantek_frames(scope, (volts_per_div,) * 4, count=count))
    means = frames.mean(axis=(0, 2))
    stds = frames.std(axis=2).mean(axis=0)
    clipped = ((frames <= 0) | (frames >= 255)).any(axis=(0, 2))
    return means, stds, clipped


# FNIRSI

def open_fnirsi() -> Device:
    return Device.open()


def fnirsi_state(dev: Device) -> dict:
    s = dev.scope_state()
    return {
        "mode": s.mode_name, "running": s.running, "timebase_idx": s.timebase_idx,
        "timebase_code": s.timebase_code, "trig_mode": s.trig_mode_name,
        "trig_edge": s.trig_edge_name, "trig_source": s.trig_source_name,
        "trig_level": s.trig_level, "vdiv": [c.vdiv_idx for c in s.ch],
        "enabled": [c.enabled for c in s.ch], "probe": list(s.probe) if s.probe else None,
    }


def nak_name(exc: Nak) -> str:
    return proto.ERRORS.get(exc.code, hex(exc.code))


def set_mode(dev: Device, name: str) -> None:
    if dev.status().mode_name == name:
        return
    for attempt in range(3):
        try:
            dev.set_mode(name)
        except Nak as exc:
            say(f"  set_mode({name}) Nak {exc} (attempt {attempt + 1})")
        time.sleep(0.3)
        if dev.status().mode_name == name:
            return
    raise RuntimeError(f"FNIRSI did not reach mode {name}")


def meter_function_id(dev: Device) -> int:
    return dev.meter_function(DC_FUNCTION).id


def meter_wait_function(dev: Device, function_id: int, timeout=8.0) -> proto.MeterReading:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            r = dev.meter()
            if r.submode == function_id:
                return r
        except Nak as exc:
            if nak_name(exc) != "NOT_READY":
                raise
        time.sleep(0.1)
    raise RuntimeError(f"meter function {function_id} not in force after {timeout} s")


def meter_readings(dev: Device, count: int, function_id: int, skip=2, timeout=30.0):
    """`count` new normal readings of `function_id`, after `skip` new readings (settling)."""
    values, last, skipped = [], None, 0
    deadline = time.monotonic() + timeout
    while len(values) < count:
        if time.monotonic() > deadline:
            raise RuntimeError(f"meter: {len(values)} of {count} readings in {timeout} s")
        try:
            r = dev.meter()
        except Nak:
            time.sleep(0.05)
            continue
        if r.update_count == last:
            time.sleep(0.04)
            continue
        last = r.update_count
        if r.submode != function_id or r.hold:
            continue
        if skipped < skip:
            skipped += 1
            continue
        if r.result == "normal":
            values.append(r.value)
    return np.array(values)


def restore(dev: Device | None, scope: Scope | None) -> list[str]:
    """Put back the FNIRSI settings of fnirsi-before.json; switch the Hantek generator off.
    Return the differences that stay (empty = restored)."""
    problems = []
    if scope is not None:
        try:
            hantek_off(scope)
        except Exception as exc:          # noqa: BLE001 - report, go on with the FNIRSI
            problems.append(f"Hantek generator off: {exc}")
    if dev is None or not BEFORE.is_file():
        return problems
    before = json.loads(BEFORE.read_text(encoding="utf-8"))
    want = before["scope_state"]
    try:
        set_mode(dev, "scope")
        now = fnirsi_state(dev)
        for ch in (1, 2):
            if want["probe"] and now["probe"] and now["probe"][ch - 1] != want["probe"][ch - 1]:
                dev.set_probe(ch, want["probe"][ch - 1])
            if now["vdiv"][ch - 1] != want["vdiv"][ch - 1]:
                dev.set_vdiv(ch, want["vdiv"][ch - 1])        # channel 1 or 2
        if now["timebase_idx"] != want["timebase_idx"]:
            dev.set_timebase(want["timebase_idx"])
        if (now["trig_mode"], now["trig_edge"], now["trig_source"], now["trig_level"]) != (
                want["trig_mode"], want["trig_edge"], want["trig_source"], want["trig_level"]):
            dev.set_trigger(want["trig_mode"], want["trig_edge"], want["trig_source"],
                            want["trig_level"])
        if now["running"] != want["running"] and want["trig_mode"] != "single":
            dev.run_stop(want["running"])
        function = before.get("meter_function")
        if function is not None:
            set_mode(dev, "meter")
            r = None
            try:
                r = dev.meter()
            except Nak:
                pass
            if r is None or r.submode != function:
                dev.set_meter_function(function)
                meter_wait_function(dev, function)
        set_mode(dev, before["status"]["mode_name"])
        after = fnirsi_state(dev)
        for key in ("vdiv", "timebase_idx", "trig_mode", "trig_edge", "trig_source",
                    "trig_level", "probe", "mode"):
            if after[key] != want[key] and not (key == "mode"):
                problems.append(f"FNIRSI {key}: {after[key]} (before {want[key]})")
        if dev.status().mode_name != before["status"]["mode_name"]:
            problems.append(f"FNIRSI mode {dev.status().mode_name} "
                            f"(before {before['status']['mode_name']})")
    except Exception as exc:              # noqa: BLE001 - report it
        problems.append(f"FNIRSI restore: {exc!r}")
    return problems


def session(body):
    """Open both units, run body(dev, scope, results), restore in a finally."""
    results: list[bool] = []
    dev = scope = None
    try:
        dev = open_fnirsi()
        if not BEFORE.is_file():
            raise SystemExit("Run `crosscheck info` first (it saves "
                             "instruments/crosscheck/data/fnirsi-before.json).")
        scope = open_hantek()
        body(dev, scope, results)
    finally:
        problems = restore(dev, scope)
        check(results, "restore (FNIRSI settings as before, Hantek generator off)",
              not problems, "; ".join(problems))
        if scope is not None:
            scope.close()
        if dev is not None:
            dev.close()
    say(f"{sum(results)} of {len(results)} PASS")
    return 0 if all(results) else 1


# Subcommands

def jsonable(obj):
    if dataclasses.is_dataclass(obj):
        return {k: jsonable(v) for k, v in dataclasses.asdict(obj).items()}
    if isinstance(obj, dict):
        return {k: jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, bytes):
        return obj.hex()
    return obj


# dc: two passes (the FNIRSI modes are exclusive, reference §30)

FNIRSI_DC_TIMEBASE = 12         # 250 kHz, tier measured
FNIRSI_RANGES = range(10)


def dc_levels(volts_per_div: float) -> list[float]:
    top = min(3.5 * volts_per_div, LEVEL_LIMIT)
    return [round(v, 3) for v in np.linspace(-top, top, 7)]


def enter_meter(dev: Device) -> int:
    """Meter mode, function DC voltage. Record the function in force before (for restore)."""
    set_mode(dev, "meter")
    fid = meter_function_id(dev)
    before = json.loads(BEFORE.read_text(encoding="utf-8"))
    if before.get("meter_function") is None:
        deadline, r = time.monotonic() + 8, None
        while r is None and time.monotonic() < deadline:
            try:
                r = dev.meter()
            except Nak:
                time.sleep(0.2)
        if r is not None:
            before["meter_function"] = r.submode
            BEFORE.write_text(json.dumps(before, indent=1), encoding="utf-8")
            say(f"  meter function before: {r.submode} (saved for restore)")
    r = None
    try:
        r = dev.meter()
    except Nak:
        pass
    if r is None or r.submode != fid:
        dev.set_meter_function(fid)
    meter_wait_function(dev, fid)
    return fid


class NoRecords(RuntimeError):
    """The FNIRSI made no new record. Seen in stage 130: no records while a channel is at
    count 0 (clipped low), also in Auto with Run."""


def fnirsi_frames(dev: Device, count=4, timeout=4.0):
    """`count` new captures of CH1 and CH2 (after one discarded): list of (ch1, ch2) arrays
    after head_skip, and the waveform headers of the last capture."""
    last = None
    try:
        last = dev.waveform(3)[0].frame_id
    except Nak:
        pass
    out, waves = [], None
    deadline = time.monotonic() + timeout
    discard = True
    while len(out) < count:
        if time.monotonic() > deadline:
            if out:
                say(f"  FNIRSI: only {len(out)} of {count} new captures in {timeout} s")
                break
            raise NoRecords(f"FNIRSI: no new capture in {timeout} s")
        try:
            waves = dev.waveform(3, newer_than=last) if last is not None else dev.waveform(3)
        except Nak as exc:
            if nak_name(exc) not in ("NO_NEW_DATA", "NOT_READY", "NO_CAPTURE_DATA"):
                raise
            time.sleep(0.2)   # fast polls can hold off the Auto trigger timeout (stage 130)
            continue
        if waves[0].frame_id == last:
            time.sleep(0.2)
            continue
        last = waves[0].frame_id
        if discard:
            discard = False
            continue
        out.append(tuple(np.frombuffer(w.samples, np.uint8)[w.head_skip:].astype(float)
                         for w in waves))
    return out, waves


def fnirsi_counts(dev: Device, count=4):
    try:
        frames, waves = fnirsi_frames(dev, count)
    except NoRecords:
        waves = dev.waveform(3)
        return [{"mean": float(np.frombuffer(w.samples, np.uint8)[w.head_skip:].mean()),
                 "std": math.nan, "clipped": True, "n": 0, "stalled": True}
                for w in waves], waves
    rows = []
    for ch in (0, 1):
        data = np.concatenate([f[ch] for f in frames])
        rows.append({"mean": float(data.mean()), "std": float(np.mean([f[ch].std()
                                                                        for f in frames])),
                     "clipped": bool(((data <= FNIRSI_BOTTOM) | (data >= FNIRSI_TOP)).any()),
                     "n": int(data.size)})
    return rows, waves


# Gains from dc (data/dc-fit.csv): used to give volts in amp, match, rolloff, export.

def load_fits() -> list[dict]:
    path = DATA / "dc-fit.csv"
    if not path.is_file():
        raise SystemExit(f"No {path.relative_to(ROOT)} (amp, match, rolloff, export use "
                         "its gains). A stage plan copies a new `dc` fit there.")
    rows = []
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append({k: (float(v) if v not in ("", None) and k not in ("unit", "what")
                             and v not in ("True", "False") else v) for k, v in r.items()})
    return rows


def hantek_fit(fits, ch: int, rng: float) -> tuple[float, float]:
    """(volts per code, zero code) of Hantek channel `ch` (1-4) on range `rng`."""
    for r in fits:
        if r["unit"] == "hantek" and r["what"] == f"CH{ch}" and r["range_v_div"] == rng:
            return r["gain_v_per_code"], r["zero_code"]
    return rng / CODES_PER_DIV, float(CENTER)


def fnirsi_fit(fits, ch: int, idx: int) -> tuple[float, float] | None:
    """(counts per volt, zero count) of FNIRSI channel `ch` (1, 2) on range `idx`."""
    for r in fits:
        if r["unit"] == "fnirsi" and r["what"] == f"CH{ch}" and int(r["range_idx"]) == idx:
            return r["counts_per_volt"], r["zero_count"]
    return None


def fnirsi_range_for(fits, peak: float, margin=12) -> int:
    """The FNIRSI range with the most counts per volt that keeps zero +- 1.2 x peak inside
    margin..255-margin on both channels."""
    best = None
    for idx in FNIRSI_RANGES:
        f1, f2 = fnirsi_fit(fits, 1, idx), fnirsi_fit(fits, 2, idx)
        if not f1 or not f2:
            continue
        if all(margin <= z - 1.2 * peak * c and z + 1.2 * peak * c <= 255 - margin
               for c, z in (f1, f2)):
            if best is None or f1[0] > fnirsi_fit(fits, 1, best)[0]:
                best = idx
    if best is None:
        raise SystemExit(f"No FNIRSI range keeps +-{peak} V on the screen (dc-fit.csv).")
    return best


def hantek_range_for(peak: float) -> float:
    return min(r for r in HANTEK_RANGES if 1.15 * peak <= 4.5 * r)


def plateaus(times, values):
    """High and low plateau means of a slow square. Drop runs cut by the record ends, and the
    first two and the last reading of each run."""
    values = np.asarray(values, float)
    mid = (values.max() + values.min()) / 2
    high = values > mid
    runs, start = [], 0
    for i in range(1, len(values) + 1):
        if i == len(values) or high[i] != high[start]:
            runs.append((start, i))
            start = i
    hi, lo = [], []
    for s, e in runs[1:-1]:
        part = values[s + 2:e - 1]
        (hi if high[s] else lo).extend(part)
    return (float(np.mean(hi)) if hi else math.nan, float(np.mean(lo)) if lo else math.nan,
            len(hi), len(lo))


# match: channels against each other (no reference)

def vpp_rms(codes) -> float:
    """Vpp of a sine from its RMS, in the units of `codes`."""
    x = np.asarray(codes, float)
    return 2 * math.sqrt(2) * float(np.sqrt(np.mean((x - x.mean()) ** 2)))


def fnirsi_scope(dev: Device, idx: int, timebase: int) -> None:
    set_mode(dev, "scope")
    st = fnirsi_state(dev)
    if st["trig_mode"] != "auto":
        dev.set_trigger("auto", st["trig_edge"], st["trig_source"], st["trig_level"])
    for ch in (1, 2):
        if st["vdiv"][ch - 1] != idx:
            dev.set_vdiv(ch, idx)
    if st["timebase_idx"] != timebase:
        dev.set_timebase(timebase)
    if not dev.scope_state().running:
        dev.run_stop(True)


def fnirsi_timebase_for(desc, freq: float, samples=16) -> int:
    """The code with the lowest rate that gives >= `samples` per period; else the highest rate
    (the largest code that has it)."""
    rates = [(code, r) for code, (r, tier) in enumerate(desc.rates) if r]
    good = [(r, -code) for code, r in rates if r >= samples * freq]
    if good:
        return -min(good)[1]
    top = max(r for _, r in rates)
    return max(code for code, r in rates if r == top)


# clock: frequency of the same sine against each clock

def frequency(x, rate: float) -> tuple[float, int]:
    """Frequency from rising zero crossings (hysteresis 20 % of the peak, linear
    interpolation, a line through the crossing times). Return (Hz, crossings)."""
    x = np.asarray(x, float) - np.mean(x)
    h = 0.2 * (np.percentile(x, 99) - np.percentile(x, 1)) / 2
    times, armed = [], False
    for i in range(len(x) - 1):
        if x[i] < -h:
            armed = True
        elif armed and x[i] < 0 <= x[i + 1]:
            times.append(i + x[i] / (x[i] - x[i + 1]))
            armed = False
    times = np.array(times)
    if len(times) < 3:
        return math.nan, len(times)
    period = np.median(np.diff(times))
    k = np.round((times - times[0]) / period)
    _, slope, _ = fit_line(k, times)
    f0 = rate / slope
    # Refine with all samples: phase of x * exp(-j 2 pi f0 t) in blocks of whole periods;
    # the phase slope is the frequency error.
    n = np.arange(len(x))
    z = x * np.exp(-2j * np.pi * f0 * n / rate)
    periods = len(times)
    block = int(round(rate / f0 * max(1, periods // 16)))
    nb = len(x) // block
    if nb < 4:
        return f0, len(times)
    phase = np.unwrap(np.angle(z[:nb * block].reshape(nb, block).mean(axis=1)))
    centers = (np.arange(nb) * block + (block - 1) / 2) / rate
    _, dphi, _ = fit_line(centers, phase)
    return f0 + dphi / (2 * np.pi), len(times)
