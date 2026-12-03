r"""crosscheck: Hantek 6254BD and FNIRSI 2C53T check each other (stage 130).

Bench: Hantek Gen Out -> Hantek CH1-CH4, FNIRSI CH1 and CH2 (DC coupling, probe x1), and the
FNIRSI meter (V, COM). The FNIRSI meter (DC volts) is the reference. See
`.llm/instruments/crosscheck/handoff.md` and `.llm/references/fnirsi-2c53t-openscope.md`.

Run from the workspace root (C-01: -I):
    uv run --project hantek6254 python -I .llm\instruments\crosscheck\crosscheck.py info
    ... crosscheck.py dc | dcfit | load | amp | match | rolloff | clock | restore
    ... crosscheck.py export | gaincheck          (stage 135, in gain.py)

Helpers are in bench.py (split in stage 135: 40 KB cap). Each subcommand writes `.llm/scratch/crosscheck/<name>.csv`, and in a `finally` puts the
FNIRSI settings of `fnirsi-before.json` back and switches the Hantek generator off.
Exit 0 = all PASS (or values recorded).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))   # bench.py (python -I adds no path)

from bench import *  # noqa: E402,F401,F403 - the helpers and constants of the instrument


def cmd_info() -> int:
    results: list[bool] = []
    dev = open_fnirsi()
    try:
        status = dev.status()
        desc = dev.description(refresh=True)
        state = fnirsi_state(dev)
        try:
            siggen = jsonable(dev.siggen())
        except Nak as exc:
            siggen = f"Nak {exc}"
        function = None
        if status.mode_name == "meter":
            try:
                function = dev.meter().submode
            except Nak:
                pass
        say(f"FNIRSI firmware {status.fw_version}, protocol {status.proto_version}, mode "
            f"{status.mode_name}, battery {status.battery_pct} % ({status.battery_mv} mV), "
            f"API level {desc.api_level}")
        say(f"  scope state {state}")
        say(f"  siggen {siggen}")
        say(f"  meter function in force: {function} (read only in meter mode)")
        say(f"  counts/div {desc.counts_per_div}, samples/div {desc.samples_per_div}")
        for ch in (1, 2):
            say(f"  CH{ch} ranges (uV/div at BNC, tier): {list(desc.ranges[ch - 1])}")
        say(f"  rates (Hz, tier) per timebase code: {list(desc.rates)}")
        say("  meter functions: " + ", ".join(f"{f.id}:{f.cli_name}{'' if f.usable else '(x)'}"
                                              for f in desc.meter_functions))
        if BEFORE.is_file():
            say(f"  {BEFORE.name} exists: kept (it holds the state before the first run)")
        else:
            OUT.mkdir(parents=True, exist_ok=True)
            BEFORE.write_text(json.dumps({
                "saved": time.strftime("%Y-%m-%d %H:%M:%S"),
                "status": dict(jsonable(status), mode_name=status.mode_name),
                "scope_state": state, "meter_function": function, "siggen": siggen,
                "description": jsonable(desc)}, indent=1), encoding="utf-8")
            say(f"  saved {BEFORE.relative_to(ROOT)}")
        check(results, "FNIRSI probes x1", state["probe"] in (None, [1, 1]),
              f"probe {state['probe']}")
        check(results, "FNIRSI channels on", all(state["enabled"]), f"{state['enabled']}")
    finally:
        dev.close()
    scope = open_hantek()
    try:
        trim, gain = default_trim_path(), default_gain_path()
        say(f"Hantek {scope.device_id!r}, FPGA {scope.fpga_version}, DDS scale "
            f"{scope.dds_scale:.4f}")
        say(f"  zero trim {trim.name}: {'yes' if trim.is_file() else 'no file'}, "
            f"{len(scope.zero_trim)} entries; gain match {gain.name}: "
            f"{'yes' if gain.is_file() else 'no file'}, {len(scope.gain_match)} entries")
        hantek_off(scope)
    finally:
        scope.close()
    say(f"{sum(results)} of {len(results)} PASS")
    return 0 if all(results) else 1


def cmd_restore() -> int:
    return session(lambda dev, scope, results: None)


def dc_pairs() -> list[tuple[float, float]]:
    ranges = (0.1, 1.0) if QUICK else HANTEK_RANGES
    return [(r, v) for r in ranges for v in dc_levels(r)]


def cmd_dc() -> int:
    def body(dev: Device, scope: Scope, results: list) -> None:
        rows = []
        try:
            passes(dev, scope, results, rows)
        finally:
            if rows:
                write_csv(DC_NAME, rows)
                write_rows(DC_NAME, rows)
        dc_fits(rows, results)

    def passes(dev: Device, scope: Scope, results: list, rows: list) -> None:
        t0 = time.monotonic()
        pairs = dc_pairs()

        def level(v):
            hantek_generator(scope, "dc", offset=v)
            time.sleep(SETTLE)

        if RESUME:
            rows.extend(r for r in read_rows(DC_NAME) if r["kind"] != "fnirsi")
            fnirsi_scope(dev, 0, FNIRSI_DC_TIMEBASE)
            fnirsi_pass(dev, pairs, rows, level, t0)
            return

        # Pass M: meter and Hantek.
        fid = enter_meter(dev)
        drift = {}
        for v in (0.0, 1.0):
            level(v)
            drift[v] = [meter_readings(dev, 20, fid).mean()]
        hantek_m = {}
        for i, (rng, v) in enumerate(pairs):
            level(v)
            means, stds, clipped = hantek_codes(scope, rng)
            hantek_m[(rng, v)] = means
            m = meter_readings(dev, 20, fid)
            r = dev.meter()
            rows.append({"kind": "meter", "pass": "M", "hantek_range": rng, "set_v": v,
                         "meter_v": m.mean(), "meter_std": m.std(), "n": m.size,
                         "display": r.display, "negative": r.negative, "unit": r.unit})
            for ch in range(4):
                rows.append({"kind": "hantek", "pass": "M", "hantek_range": rng, "set_v": v,
                             "ch": ch + 1, "code": means[ch], "code_std": stds[ch],
                             "clipped": clipped[ch]})
            say(f"  M {i + 1}/{len(pairs)} {rng:g} V/div set {v:+.3f} V: meter "
                f"{m.mean():+.5f} V (sd {m.std() * 1e3:.2f} mV, '{r.display}'), Hantek codes "
                + " ".join(f"{c:.2f}" for c in means) + f"  [{time.monotonic() - t0:.0f} s]")
        # Generator transfer sweep, up and down (meter, Hantek CH1 at 1 V/div).
        sweep = [] if QUICK else GEN_SWEEP + GEN_SWEEP[::-1]
        for i, v in enumerate(sweep):
            level(v)
            means, stds, clipped = hantek_codes(scope, 1.0, count=2)
            m = meter_readings(dev, 8, fid)
            rows.append({"kind": "gen", "pass": "M", "dir": "up" if i < len(GEN_SWEEP)
                         else "down", "set_v": v, "meter_v": m.mean(), "meter_std": m.std(),
                         "n": m.size, "code": means[0], "code_std": stds[0]})
            say(f"  gen {v:+.1f} V: meter {m.mean():+.4f} V (sd {m.std() * 1e3:.2f} mV), "
                f"CH1 {means[0]:.2f} (sd {stds[0]:.2f})  [{time.monotonic() - t0:.0f} s]")
        for v in (0.0, 1.0):
            level(v)
            drift[v].append(meter_readings(dev, 20, fid).mean())
        worst = max(abs(b - a) for a, b in drift.values())
        check(results, "meter drift over pass M <= 1 mV", worst <= 1e-3,
              " ".join(f"{v:g} V: {a:+.5f} -> {b:+.5f}" for v, (a, b) in drift.items()))
        neg = [r for r in rows if r["kind"] == "meter" and r["set_v"] < -0.1]
        check(results, "meter value has the sign (negative levels)",
              all(r["meter_v"] < 0 and r["negative"] for r in neg),
              f"{len(neg)} levels, e.g. '{neg[0]['display']}' -> {neg[0]['meter_v']:+.5f}")

        # Pass S: FNIRSI scope, Hantek again.
        set_mode(dev, "scope")
        st = fnirsi_state(dev)
        if st["trig_mode"] != "auto":
            dev.set_trigger("auto", st["trig_edge"], st["trig_source"], st["trig_level"])
        if st["timebase_idx"] != FNIRSI_DC_TIMEBASE:
            dev.set_timebase(FNIRSI_DC_TIMEBASE)
        if not st["running"]:
            dev.run_stop(True)
        worst = 0.0
        for rng, v in pairs:
            level(v)
            means, stds, clipped = hantek_codes(scope, rng)
            for ch in range(4):
                rows.append({"kind": "hantek", "pass": "S", "hantek_range": rng, "set_v": v,
                             "ch": ch + 1, "code": means[ch], "code_std": stds[ch],
                             "clipped": clipped[ch]})
                diff = means[ch] - hantek_m[(rng, v)][ch]
                if not clipped[ch]:
                    worst = max(worst, abs(diff))
                if abs(diff) > 0.2:
                    say(f"  repeat {rng:g} V/div {v:+.3f} V CH{ch + 1}: M "
                        f"{hantek_m[(rng, v)][ch]:.2f}, S {means[ch]:.2f}")
        say(f"  per channel: largest pass S - pass M {worst:.3f} code (information; zero "
            f"drift G-08 and code steps; the source check is in the fits)")
        fnirsi_pass(dev, pairs, rows, level, t0)

    def fnirsi_pass(dev, pairs, rows, level, t0):
        levels = sorted({v for _, v in pairs}, key=abs)
        for idx in ((6,) if QUICK else FNIRSI_RANGES):
            for ch in (1, 2):
                dev.set_vdiv(ch, idx)
            stop = {1: False, -1: False}
            for v in levels:
                sign = 1 if v >= 0 else -1
                if stop[sign]:
                    continue
                level(v)
                counts, waves = fnirsi_counts(dev)
                for ch in (0, 1):
                    c = counts[ch]
                    rows.append({"kind": "fnirsi", "pass": "S", "fnirsi_range": idx,
                                 "set_v": v, "ch": ch + 1, "count": c["mean"],
                                 "count_std": c["std"], "clipped": c["clipped"], "n": c["n"],
                                 "vdiv_idx": waves[ch].vdiv_idx,
                                 "timebase_idx": waves[ch].timebase_idx,
                                 "uv_per_div": waves[ch].uv_per_div,
                                 "counts_per_div": waves[ch].counts_per_div})
                if (counts[0]["clipped"] and counts[1]["clipped"]) or counts[0].get("stalled"):
                    stop[sign] = True
            say(f"  S FNIRSI range {idx} done [{time.monotonic() - t0:.0f} s]")

    return session(body)


def dc_fits(rows: list[dict], results: list) -> None:
    fits = []
    meter = {}
    for r in rows:
        if r["kind"] == "meter":
            meter.setdefault(r["set_v"], []).append(r["meter_v"])
    meter = {v: float(np.mean(m)) for v, m in meter.items()}
    # Generator: meter volts against the set level.
    sets = sorted(meter)
    a, b, res = fit_line(sets, [meter[v] for v in sets])
    fits.append({"unit": "hantek-gen", "what": "dc", "slope": b, "intercept_v": a,
                 "max_residual_v": float(np.abs(res).max()), "points": len(sets)})
    say(f"Generator DC: meter = {b:.5f} x set {a * 1e3:+.2f} mV (largest residual "
        f"{np.abs(res).max() * 1e3:.2f} mV)")
    # Hantek: code = zero + volts / gain (pass M).
    say("Hantek  range   ch  gain error %   zero (code)   residual (code)")
    for rng in HANTEK_RANGES:
        for ch in range(1, 5):
            pts = [(meter[r["set_v"]], r["code"]) for r in rows
                   if r["kind"] == "hantek" and r["pass"] == "M" and r["hantek_range"] == rng
                   and r["ch"] == ch and not r["clipped"]]
            if len(pts) < 3:
                continue
            a, b, res = fit_line(*zip(*pts))
            gain = 1 / b                       # volts per code
            nominal = rng / CODES_PER_DIV
            fits.append({"unit": "hantek", "what": f"CH{ch}", "range_v_div": rng,
                         "gain_v_per_code": gain, "gain_error_pct": (gain / nominal - 1) * 100,
                         "zero_code": a, "zero_from_center": a - CENTER,
                         "max_residual_code": float(np.abs(res).max()), "points": len(pts)})
            say(f"        {rng:6g}  CH{ch}  {(gain / nominal - 1) * 100:+8.2f}     "
                f"{a:8.2f}       {np.abs(res).max():.3f}")
    # Node shift between the passes (the FNIRSI mode loads the node, stage 130): the Hantek
    # channels (ranges >= 0.1 V/div, fitted gains) give pass S - pass M for each level.
    gains = {(f["what"], f["range_v_div"]): f["gain_v_per_code"] for f in fits
             if f["unit"] == "hantek"}
    code = {(r["pass"], r["hantek_range"], r["set_v"], r["ch"]): r["code"] for r in rows
            if r["kind"] == "hantek" and not r["clipped"]}
    shifts = {}
    for (p, rng, v, ch), c in code.items():
        if p == "S" and rng >= 0.1 and ("M", rng, v, ch) in code and (f"CH{ch}", rng) in gains:
            shifts.setdefault(v, []).append((c - code[("M", rng, v, ch)])
                                            * gains[(f"CH{ch}", rng)])
    shift = {v: float(np.mean(s)) for v, s in shifts.items()}
    big = sorted(shift.items(), key=lambda kv: -abs(kv[1]))[:3]
    say("Node shift pass S - pass M (Hantek): largest "
        + ", ".join(f"{v:+.3f} V: {s * 1e3:+.1f} mV" for v, s in big))
    for v, s in shift.items():
        fits.append({"unit": "node", "what": "shift_S_minus_M", "set_v": v, "shift_v": s})
    # Source check: the mean of CH1-CH4 (pass S - pass M) for each range and level, within
    # max(1 mV, 0.25 code), for levels where the FNIRSI mode does not load the node.
    worst, where = 0.0, ""
    for rng in HANTEK_RANGES:
        for v in sorted({k[2] for k in code if k[1] == rng}):
            if not UNLOADED[0] <= v <= UNLOADED[1]:
                continue
            d = [(code[("S", rng, v, ch)] - code[("M", rng, v, ch)]) * rng / CODES_PER_DIV
                 for ch in range(1, 5)
                 if ("S", rng, v, ch) in code and ("M", rng, v, ch) in code]
            if not d:
                continue
            limit = max(1e-3, 0.25 * rng / CODES_PER_DIV)
            ratio = abs(float(np.mean(d))) / limit
            if ratio > worst:
                worst, where = ratio, f"{rng:g} V/div {v:+.3f} V: {np.mean(d) * 1e3:+.2f} mV"
    check(results, f"source repeat: CH1-CH4 mean pass S - pass M within max(1 mV, 0.25 code)"
          f" for {UNLOADED[0]} to {UNLOADED[1]} V", worst <= 1.0,
          f"worst {where} ({worst:.2f} of the limit)")
    # FNIRSI: count = zero + counts_per_volt x volts (volts = meter + node shift).
    meter = {v: m + shift.get(v, 0.0) for v, m in meter.items()}
    say("FNIRSI  range  ch  counts/V    V/div (32 counts)  zero count  residual  points  "
        "unit #1 V/div")
    for idx in FNIRSI_RANGES:
        for ch in (1, 2):
            sel = [r for r in rows if r["kind"] == "fnirsi" and r["fnirsi_range"] == idx
                   and r["ch"] == ch and not r["clipped"]]
            if len(sel) < 3:
                say(f"        {idx:5d}  CH{ch}  only {len(sel)} levels on the screen")
                continue
            a, b, res = fit_line([meter[r["set_v"]] for r in sel], [r["count"] for r in sel])
            while len(sel) > 3 and np.abs(res).max() > 3:     # a rail that the test missed
                worst = int(np.abs(res).argmax())
                say(f"        {idx:5d}  CH{ch}  drop {sel[worst]['set_v']:+.3f} V (count "
                    f"{sel[worst]['count']:.1f}, residual {res[worst]:+.1f})")
                sel = sel[:worst] + sel[worst + 1:]
                a, b, res = fit_line([meter[r["set_v"]] for r in sel],
                                     [r["count"] for r in sel])
            cpd = sel[0]["counts_per_div"] or 32
            unit1 = sel[0]["uv_per_div"] / 1e6 if sel[0]["uv_per_div"] else None
            vdiv = cpd / b
            fits.append({"unit": "fnirsi", "what": f"CH{ch}", "range_idx": idx,
                         "counts_per_volt": b, "v_per_div": vdiv, "zero_count": a,
                         "max_residual_count": float(np.abs(res).max()), "points": len(sel),
                         "unit1_v_per_div": unit1,
                         "vs_unit1_pct": (vdiv / unit1 - 1) * 100 if unit1 else None,
                         "level_min_v": min(meter[r["set_v"]] for r in sel),
                         "level_max_v": max(meter[r["set_v"]] for r in sel)})
            say(f"        {idx:5d}  CH{ch}  {b:9.3f}  {vdiv:10.5f}         {a:8.2f}   "
                f"{np.abs(res).max():6.2f}   {len(sel):3d}    "
                + (f"{unit1:.5f} ({(vdiv / unit1 - 1) * 100:+.1f} %)" if unit1 else "-"))
    # Generator transfer sweep: where does it leave the line of the +-2 V fit?
    gen = [r for r in rows if r["kind"] == "gen"]
    if gen:
        up = [r for r in gen if r["dir"] == "up"]
        lin = [r for r in up if abs(r["set_v"]) <= LEVEL_LIMIT + 1e-9]
        a, b, _ = fit_line([r["set_v"] for r in lin], [r["meter_v"] for r in lin])
        say(f"Generator sweep: line {b:.5f} x set {a * 1e3:+.2f} mV (|set| <= {LEVEL_LIMIT} V)")
        say("  set V   up meter V  down meter V  off line mV (up)  meter sd mV (up, down)")
        down = {r["set_v"]: r for r in gen if r["dir"] == "down"}
        linear = []
        for r in up:
            d = down.get(r["set_v"])
            off = r["meter_v"] - (a + b * r["set_v"])
            if abs(off) <= 0.01:
                linear.append(r["set_v"])
            say(f"  {r['set_v']:+5.1f}  {r['meter_v']:+10.4f}  "
                + (f"{d['meter_v']:+10.4f}" if d else "      -   ")
                + f"  {off * 1e3:+12.1f}      {r['meter_std'] * 1e3:.2f}, "
                + (f"{d['meter_std'] * 1e3:.2f}" if d else "-"))
        hyst = max((abs(r["meter_v"] - down[r["set_v"]]["meter_v"]) for r in up
                    if r["set_v"] in down), default=0.0)
        fits.append({"unit": "hantek-gen", "what": "sweep", "slope": b, "intercept_v": a,
                     "linear_from_v": min(linear), "linear_to_v": max(linear),
                     "max_up_down_v": hyst, "points": len(gen)})
        say(f"  within 10 mV of the line: set {min(linear):+.1f} to {max(linear):+.1f} V; "
            f"largest up/down difference {hyst * 1e3:.1f} mV")
    write_csv(DC_NAME + "-fit", fits)


def cmd_dcfit() -> int:
    """The dc fits again from dc.json (no USB)."""
    dc_fits(read_rows(DC_NAME), [])
    return 0


# amp: generator amplitude path against the meter (G-12)

AMP_SET = (0.5, 1.0, 1.5)       # meter part: FNIRSI meter mode loads the node below -1.8 V
AMP_SCOPE_SET = (0.5, 1.0, 1.5, 2.0, 2.5, 3.0)   # Hantek part, FNIRSI in scope mode
AMP_FREQ = 0.05                 # Hz: 10 s per plateau
AMP_TIME = 45.0                 # s per amplitude: two periods and a part


def cmd_amp() -> int:
    def body(dev: Device, scope: Scope, results: list) -> None:
        fits = load_fits()
        fid = enter_meter(dev)
        rows, summary = [], []
        for amp in AMP_SET:
            rng = hantek_range_for(amp * 1.1)
            vpc, zero = hantek_fit(fits, 1, rng)
            hantek_generator(scope, "square", AMP_FREQ, amp, 0.0)
            t0, last, next_h = time.monotonic(), None, 0.0
            mt, mv, ht, hv = [], [], [], []
            while time.monotonic() - t0 < AMP_TIME:
                now = time.monotonic() - t0
                if now >= next_h:
                    frames = hantek_frames(scope, (rng, 1.0, 1.0, 1.0), channels=(0,),
                                           depth=4096, count=1)
                    ht.append(now)
                    hv.append((frames[0][0].mean() - zero) * vpc)
                    next_h = now + 0.5
                try:
                    r = dev.meter()
                except Nak:
                    time.sleep(0.05)
                    continue
                if r.update_count != last and r.submode == fid and r.result == "normal":
                    mt.append(time.monotonic() - t0)
                    mv.append(r.value)
                last = r.update_count
                time.sleep(0.04)
            m_hi, m_lo, n_hi, n_lo = plateaus(mt, mv)
            h_hi, h_lo, _, _ = plateaus(ht, hv)
            m_amp, m_off = (m_hi - m_lo) / 2, (m_hi + m_lo) / 2
            h_amp, h_off = (h_hi - h_lo) / 2, (h_hi + h_lo) / 2
            s120 = 0.952 * amp - 0.003
            for t, v in zip(mt, mv):
                rows.append({"kind": "meter", "set_amp": amp, "t": t, "v": v})
            for t, v in zip(ht, hv):
                rows.append({"kind": "hantek", "set_amp": amp, "range": rng, "t": t, "v": v})
            summary.append({"set_amp_v": amp, "meter_high_v": m_hi, "meter_low_v": m_lo,
                            "meter_amp_v": m_amp, "meter_offset_v": m_off,
                            "amp_error_pct": (m_amp / amp - 1) * 100, "n_high": n_hi,
                            "n_low": n_lo, "hantek_amp_v": h_amp, "hantek_offset_v": h_off,
                            "hantek_range": rng, "stage120_amp_v": s120})
            say(f"  amp {amp:.1f} V: meter high {m_hi:+.4f} low {m_lo:+.4f} -> amplitude "
                f"{m_amp:.4f} V ({(m_amp / amp - 1) * 100:+.2f} %), offset {m_off * 1e3:+.1f} mV "
                f"({n_hi}+{n_lo} readings); Hantek CH1 (dc gain) {h_amp:.4f} V, offset "
                f"{h_off * 1e3:+.1f} mV; stage 120 rule {s120:.4f} V")
        # Hantek part: FNIRSI in scope mode (no load), square 100 Hz, plateau medians in volts
        # with the dc gains of CH1.
        fnirsi_scope(dev, 7, FNIRSI_DC_TIMEBASE)
        for amp in AMP_SCOPE_SET:
            rng = hantek_range_for(amp * 1.1)
            vpc, zero = hantek_fit(fits, 1, rng)
            hantek_generator(scope, "square", 100.0, amp, 0.0)
            time.sleep(SETTLE)
            frames = hantek_frames(scope, (rng, 1.0, 1.0, 1.0), channels=(0,), rate=100e3,
                                   depth=16384)
            data = np.concatenate([f[0] for f in frames])
            volts = (data - zero) * vpc
            mid = (volts.max() + volts.min()) / 2
            hi, lo = float(np.median(volts[volts > mid])), float(np.median(volts[volts < mid]))
            h_amp, h_off = (hi - lo) / 2, (hi + lo) / 2
            summary.append({"set_amp_v": amp, "part": "hantek, FNIRSI scope mode",
                            "hantek_amp_v": h_amp, "hantek_offset_v": h_off,
                            "amp_error_pct": (h_amp / amp - 1) * 100, "hantek_range": rng,
                            "stage120_amp_v": 0.952 * amp - 0.003})
            say(f"  Hantek (FNIRSI scope mode) amp {amp:.1f} V: high {hi:+.4f} low {lo:+.4f} -> "
                f"amplitude {h_amp:.4f} V ({(h_amp / amp - 1) * 100:+.2f} %), offset "
                f"{h_off * 1e3:+.1f} mV")
        write_csv("amp", summary)
        write_rows("amp", rows)
        check(results, "amp: plateaus found for each amplitude",
              all(s["n_high"] >= 10 and s["n_low"] >= 10 for s in summary if "n_high" in s))

    return session(body)


MATCH_RANGE = 0.5               # Hantek V/div
MATCH_DC = (-1.0, 0.0, 1.0)


def cmd_match() -> int:
    def body(dev: Device, scope: Scope, results: list) -> None:
        fits = load_fits()
        idx = fnirsi_range_for(fits, 1.1)
        fnirsi_scope(dev, idx, 14)                # 50 kHz: 18 periods of 1 kHz
        fz = [fnirsi_fit(fits, ch, idx) for ch in (1, 2)]
        rows = []
        hantek_generator(scope, "sine", 1000.0, 1.0, 0.0)
        time.sleep(SETTLE)
        frames = hantek_frames(scope, (MATCH_RANGE,) * 4)
        for ch in range(4):
            vpc, zero = hantek_fit(fits, ch + 1, MATCH_RANGE)
            vpp = np.mean([vpp_rms(f[ch]) for f in frames])
            rows.append({"what": "sine 1 kHz 1 V", "unit": "hantek", "ch": ch + 1,
                         "vpp_nominal_v": vpp * MATCH_RANGE / CODES_PER_DIV,
                         "vpp_dc_gain_v": vpp * vpc})
        ff, _ = fnirsi_frames(dev, 4)
        for ch in (0, 1):
            cpv = fz[ch][0]
            vpp = np.mean([vpp_rms(f[ch]) for f in ff])
            rows.append({"what": "sine 1 kHz 1 V", "unit": "fnirsi", "ch": ch + 1,
                         "fnirsi_range": idx, "vpp_counts": vpp, "vpp_dc_gain_v": vpp / cpv})
        for v in MATCH_DC:
            hantek_generator(scope, "dc", offset=v)
            time.sleep(SETTLE)
            means, _, _ = hantek_codes(scope, MATCH_RANGE)
            for ch in range(4):
                vpc, zero = hantek_fit(fits, ch + 1, MATCH_RANGE)
                rows.append({"what": f"dc {v:+.1f} V", "unit": "hantek", "ch": ch + 1,
                             "mean_nominal_v": (means[ch] - CENTER) * MATCH_RANGE
                             / CODES_PER_DIV, "mean_dc_gain_v": (means[ch] - zero) * vpc})
            counts, _ = fnirsi_counts(dev)
            for ch in (0, 1):
                cpv, zero = fz[ch]
                rows.append({"what": f"dc {v:+.1f} V", "unit": "fnirsi", "ch": ch + 1,
                             "fnirsi_range": idx, "mean_counts": counts[ch]["mean"],
                             "mean_dc_gain_v": (counts[ch]["mean"] - zero) / cpv})
        write_csv("match", rows)
        for what in ["sine 1 kHz 1 V"] + [f"dc {v:+.1f} V" for v in MATCH_DC]:
            for unit, key in (("hantek", "vpp_nominal_v"), ("hantek", "vpp_dc_gain_v"),
                              ("fnirsi", "vpp_dc_gain_v"), ("hantek", "mean_nominal_v"),
                              ("hantek", "mean_dc_gain_v"), ("fnirsi", "mean_dc_gain_v")):
                vals = [r[key] for r in rows if r["what"] == what and r["unit"] == unit
                        and key in r]
                if vals:
                    say(f"  {what:15s} {unit:6s} {key:15s} "
                        + " ".join(f"{x:+.4f}" for x in vals)
                        + f"   spread {(max(vals) - min(vals)) * 1e3:.1f} mV")
        check(results, "match: values recorded", bool(rows))

    return session(body)


# rolloff: generator sine seen by both scopes (G-07)

ROLLOFF_FREQ = (1e3, 2e3, 5e3, 1e4, 2e4, 5e4, 1e5, 2e5, 5e5, 1e6, 2e6, 5e6, 1e7, 2e7, 2.5e7)
ROLLOFF_RANGE = 0.5


def cmd_rolloff() -> int:
    def body(dev: Device, scope: Scope, results: list) -> None:
        fits = load_fits()
        idx = fnirsi_range_for(fits, 1.1)
        desc = dev.description()
        rows = []
        for f in ROLLOFF_FREQ:
            code = fnirsi_timebase_for(desc, f)
            fnirsi_scope(dev, idx, code)
            hantek_generator(scope, "sine", f, 1.0, 0.0)
            time.sleep(SETTLE)
            rate = min(1e9, max(1e6, 64 * f))
            frames = hantek_frames(scope, (ROLLOFF_RANGE, 1.0, 1.0, 1.0), channels=(0,),
                                   rate=rate, depth=16384)
            vpc, _ = hantek_fit(fits, 1, ROLLOFF_RANGE)
            h = np.mean([vpp_rms(fr[0]) for fr in frames]) * vpc
            ff, waves = fnirsi_frames(dev, 4)
            cpv = fnirsi_fit(fits, 1, idx)[0]
            fv = np.mean([vpp_rms(fr[0]) for fr in ff]) / cpv
            rows.append({"freq_hz": f, "hantek_rate": scope.rate, "hantek_vpp_v": h,
                         "fnirsi_timebase": code, "fnirsi_rate": waves[0].sample_rate_hz,
                         "fnirsi_samples_per_period": (waves[0].sample_rate_hz / f
                                                       if waves[0].sample_rate_hz else None),
                         "fnirsi_range": idx, "fnirsi_vpp_v": fv})
        h0, f0 = rows[0]["hantek_vpp_v"], rows[0]["fnirsi_vpp_v"]
        say("  freq        Hantek Vpp   dB      FNIRSI Vpp   dB    (timebase, samples/period)")
        for r in rows:
            r["hantek_db"] = 20 * math.log10(r["hantek_vpp_v"] / h0)
            r["fnirsi_db"] = 20 * math.log10(r["fnirsi_vpp_v"] / f0)
            spp = r["fnirsi_samples_per_period"]
            say(f"  {r['freq_hz']:10.0f}  {r['hantek_vpp_v']:.4f}  {r['hantek_db']:+6.2f}   "
                f"{r['fnirsi_vpp_v']:.4f}  {r['fnirsi_db']:+6.2f}   ({r['fnirsi_timebase']}, "
                + (f"{spp:.1f})" if spp else "-)"))
        write_csv("rolloff", rows)
        check(results, "rolloff: values recorded", bool(rows))

    return session(body)


CLOCK_FREQ = (1e3, 1e4)
CLOCK_FNIRSI = {1e3: 15, 1e4: 12}   # timebase codes (25 kHz, 250 kHz; tier measured)


def cmd_clock() -> int:
    def body(dev: Device, scope: Scope, results: list) -> None:
        fits = load_fits()
        idx = fnirsi_range_for(fits, 1.1)
        rows = []
        for f in CLOCK_FREQ:
            fnirsi_scope(dev, idx, CLOCK_FNIRSI[f])
            hantek_generator(scope, "sine", f, 1.0, 0.0)
            time.sleep(SETTLE)
            frames = hantek_frames(scope, (0.5, 1.0, 1.0, 1.0), channels=(0,), rate=1e6,
                                   depth=65536, count=4)
            hf = [frequency(fr[0], scope.rate)[0] for fr in frames]
            ff, waves = fnirsi_frames(dev, 20, timeout=15.0)
            rate = waves[0].sample_rate_hz
            fv = [frequency(fr[0], rate)[0] for fr in ff]
            h, hs = float(np.mean(hf)), float(np.std(hf) / math.sqrt(len(hf)))
            fn, fs = float(np.nanmean(fv)), float(np.nanstd(fv) / math.sqrt(len(fv)))
            row = {"set_hz": f, "hantek_hz": h, "hantek_sem_hz": hs,
                   "hantek_vs_set_ppm": (h / f - 1) * 1e6, "fnirsi_hz": fn,
                   "fnirsi_sem_hz": fs, "fnirsi_rate": rate, "fnirsi_timebase": CLOCK_FNIRSI[f],
                   "fnirsi_tier": waves[0].timebase_tier,
                   "fnirsi_vs_hantek_ppm": (fn / h - 1) * 1e6,
                   "fnirsi_vs_hantek_sem_ppm": fs / h * 1e6}
            rows.append(row)
            say(f"  {f:g} Hz: Hantek {h:.4f} Hz (+-{hs:.4f}, {row['hantek_vs_set_ppm']:+.0f} ppm "
                f"from set); FNIRSI {fn:.3f} Hz (+-{fs:.3f}, rate {rate} Hz, tier "
                f"{waves[0].timebase_tier}); FNIRSI/Hantek {row['fnirsi_vs_hantek_ppm']:+.0f} "
                f"+- {row['fnirsi_vs_hantek_sem_ppm']:.0f} ppm")
        write_csv("clock", rows)
        check(results, "clock: values recorded", all(not math.isnan(r["fnirsi_hz"])
                                                      for r in rows))

    return session(body)


# load: does the FNIRSI mode change the node voltage? (Hantek CH1-CH4 as the transfer)

def cmd_load() -> int:
    def body(dev: Device, scope: Scope, results: list) -> None:
        fits = load_fits()
        gains = [hantek_fit(fits, ch, 1.0) for ch in range(1, 5)]
        rows, volts = [], {}
        for mode in ("meter", "scope"):
            if mode == "meter":
                fid = enter_meter(dev)
            else:
                fnirsi_scope(dev, 6, FNIRSI_DC_TIMEBASE)
            for v in GEN_SWEEP:
                hantek_generator(scope, "dc", offset=v)
                time.sleep(SETTLE)
                means, _, _ = hantek_codes(scope, 1.0, count=2)
                hv = float(np.mean([(m - z) * g for m, (g, z) in zip(means, gains)]))
                m = meter_readings(dev, 4, fid).mean() if mode == "meter" else None
                volts[(mode, v)] = hv
                rows.append({"fnirsi_mode": mode, "set_v": v, "hantek_v": hv, "meter_v": m,
                             **{f"code_ch{ch + 1}": means[ch] for ch in range(4)}})
        say("  set V   Hantek V (FNIRSI meter)  Hantek V (FNIRSI scope)  scope - meter mV  "
            "meter V")
        worst = 0.0
        for v in GEN_SWEEP:
            d = volts[("scope", v)] - volts[("meter", v)]
            mv = next(r["meter_v"] for r in rows if r["fnirsi_mode"] == "meter"
                      and r["set_v"] == v)
            say(f"  {v:+5.1f}  {volts[('meter', v)]:+10.4f}  {volts[('scope', v)]:+10.4f}  "
                f"{d * 1e3:+10.1f}   {mv:+.4f}")
            if abs(v) <= LEVEL_LIMIT + 1e-9:
                worst = max(worst, abs(d))
        write_csv("load", rows)
        check(results, f"load: node moves <= 20 mV between FNIRSI modes for |set| <= "
              f"{LEVEL_LIMIT} V", worst <= 0.02, f"largest {worst * 1e3:.1f} mV")

    return session(body)


from gain import cmd_export, cmd_gaincheck, cmd_gentrim  # noqa: E402 - stages 135, 140

COMMANDS = {"info": cmd_info, "restore": cmd_restore, "dc": cmd_dc, "dcfit": cmd_dcfit,
            "amp": cmd_amp, "match": cmd_match, "rolloff": cmd_rolloff, "clock": cmd_clock,
            "load": cmd_load, "export": cmd_export, "gaincheck": cmd_gaincheck,
            "gentrim": cmd_gentrim}


def main(argv) -> int:
    name = argv[1] if len(argv) > 1 else "info"
    if name not in COMMANDS:
        say(f"usage: crosscheck.py {' | '.join(COMMANDS)}")
        return 2
    return COMMANDS[name]()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
