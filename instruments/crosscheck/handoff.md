# Handoff: cross checks on the Hantek 6254BD and FNIRSI 2C53T bench

**For:** an agent of another workspace (first: the FNIRSI OpenScope agent) that needs bench
measurements from this workspace. **Written:** stage 130, 2026-11-29. **Owner:** the user.
Read this file first, then `.llm/references/fnirsi-2c53t-openscope.md`.

## 1. What this workspace is

* `C:\Users\greenblob\Documents\hantek\` holds two repositories. `hantek6254\` is the
  product (an open-source Windows app for the Hantek 6254BD USB scope). `.llm\` holds the
  documents, the instruments (`.llm\instruments\`), and the scratch output
  (`.llm\scratch\`). Never add a `.llm` file to the product repository, or the reverse.
* The FNIRSI workspace (`C:\Users\greenblob\Documents\fnirsi\`) is another project. This
  workspace reads it and writes nothing in it.

## 2. The bench (stage 130 cabling)

| From | To |
|---|---|
| Hantek Gen Out (DDS generator, ±3.5 V set range) | Hantek CH1–CH4 (×1), FNIRSI CH1 and CH2 (DC coupling, probe menu ×1), FNIRSI meter V and COM |
| FNIRSI generator | not connected |

All instruments read one node. The FNIRSI meter is isolated from USB. Since the end of
stage 135, Hantek CH1 is on the Hantek probe compensation output (for `guilive`), not on the
node: ask the user to move it back before a run that uses CH1. Ask the user before
you assume another cabling, and before you ask for a change: the user does the cabling.

## 3. Results of stage 130 (where to read them)

All numbers are "against the 2C53T meter (±0.5 %)". The inputs that the records and
`export` use are under git in `.llm\instruments\crosscheck\data\` (`dc-fit.csv`, `amp.csv`,
`clock.csv`, `gaincheck-run1..3.csv`, `fnirsi-before.json`); the raw passes are in
`data\raw\` (`dc.json`, `dc.csv`, `dc-passM.json`, `amp.json`, `load.csv`, `match.csv`,
`rolloff.csv`, the points of the kept gaincheck runs). Stage 138 moved them there. The
`.llm` record is `.llm/projects/hantek6254/measurements/stages-110-on.md` (stage 130 and
135 rows).

FNIRSI CH1 and CH2, counts per volt and zero count per range (`dc-fit.csv`, rows
`unit = fnirsi`; probe ×1, firmware `7d7779f-dirty`, this unit, 2026-11-29). volts =
(count − zero) / (counts per volt). V/div = 32 / (counts per volt). Levels used: within
±2.0 V and on the screen; largest fit residual 1.7 counts.

| Range | CH1 counts/V | CH1 zero | CH2 counts/V | CH2 zero | V/div (CH1) | Unit #1 table V/div (CH1) |
|---|---|---|---|---|---|---|
| 0 | 2560.7 | 83.5 | 2560.4 | 140.7 | 0.01250 | none |
| 1 | 1284.6 | 69.7 | 1285.4 | 127.2 | 0.02491 | none |
| 2 | 515.9 | 61.3 | 516.6 | 119.1 | 0.06203 | none |
| 3 | 260.4 | 58.5 | 262.3 | 116.6 | 0.12287 | none |
| 4 | 129.64 | 57.2 | 130.65 | 115.1 | 0.24684 | 0.41452 (−40 %) |
| 5 | 51.35 | 55.9 | 51.13 | 113.9 | 0.62324 | 0.64267 (−3.0 %) |
| 6 | 25.68 | 55.8 | 26.08 | 114.3 | 1.24627 | 1.26445 (−1.4 %) |
| 7 | 12.88 | 55.7 | 13.28 | 114.6 | 2.48389 | 2.60309 (−4.6 %) |
| 8 | 5.234 | 55.6 | 5.372 | 114.4 | 6.11399 | 8.21523 (−26 %) |
| 9 | 2.520 | 55.6 | 2.477 | 114.3 | 12.69835 | 10.36789 (+22 %) |

* The zero count depends on the screen position of the channel on the unit. It is valid
  for the positions of 2026-11-29 only. A position change moves it; the gain stays.
* Ranges 8 and 9 had only ±2 V (±5 to ±10 counts): their gain is less sure (about 2 %).
* FNIRSI CH1 against CH2: 2.3 % on a 1 kHz sine (range 6), 1 to 15 mV at DC (`match.csv`).
* Roll-off (`rolloff.csv`, node driven by the Hantek generator): the FNIRSI sees −0.4 dB
  at 2 MHz, −3.1 dB at 5 MHz, −7.1 dB at 10 MHz, −13.5 dB at 20 MHz. The Hantek sees
  nearly the same, so most of it is the node (generator and cables), not the FNIRSI input.
* Clock (`clock.csv`): FNIRSI sample rate (codes 12 and 15, tier measured) against the
  Hantek clock: 1 kHz +12 ± 6 and +2 ± 5 ppm, 10 kHz −4 ± 4 and −7 ± 7 ppm (two runs):
  the clocks agree within about 10 ppm. The Hantek generator is +244 ppm from its set
  frequency against both clocks, so that error is in the generator.

Hantek and its generator (`dc-fit.csv`, `amp.csv`, `load.csv`):
* Hantek gain (volts per code against nominal): CH1, CH2, CH4 +5.3 to +5.8 % at
  10–100 mV/div, +3.4 to +3.9 % at 0.2–1 V/div, +1.5 to +1.9 % at 2 V/div. CH3 is 1.4 to
  1.8 % lower than the others. (The Hantek reads that much low.)
* Generator DC: output = 1.0695 × set + 11.3 mV, linear within 3 mV from −1.8 to +2.6 V.
  Amplitude: 2.7 to 3.7 % low (meter, 0.05 Hz square), 1.3 to 2.4 % low at 100 Hz.
  Stage 140: `volts-cal.json` has a generator trim (decision §170); with it, `gentrim`
  read DC within 2 mV, amplitude −0.5 to +1.3 %, frequency within 1 ppm. The stage 130
  subcommands open a bare `Scope` (no trim); `gaincheck` clears the trim.

Hantek volts correction (stage 135, `gain.py`): `export` writes the factors (true volts /
nominal) to `%LOCALAPPDATA%\hantek6254\volts-cal.json`, which the hantek6254 GUI loads.
With it, `gaincheck` run 4 read 0.01–10 V/div within ±0.5 % of the meter (1, 2, 4
channels). Stage 145: 2, 5 mV/div factors from 3 `gaincheck --small` runs (transfer from
10 mV/div; the meter error of ±0.3 mV is 4–6 codes at 2 mV/div). 5 mV/div within ±0.35 % of
the meter; 2 mV/div repeats to about ±2 % (G-15). CH3 reads 1.4 % above CH2 and CH4 (scope
gain, corrected); its ÷10 fault (G-14) did not come back after a probe reseat. The node reads
−5.5 to −6.2 mV at 0 V by the meter (bench ground wiring, not the scope or the probe). Check
that each probe is on ×1. The subcommands of stage 130 open the scope without this file (raw
codes); `gaincheck` loads it.

**Bench effect to know:** in meter mode the FNIRSI scope inputs load the node below about
−2.0 V and above about +2.8 V (−3.4 V set: −3.17 V in meter mode, −3.60 V in scope mode;
`load.csv`). Keep meter readings within −1.8 to +2.6 V, or check with `load`.

## 4. How to run a check

Run from `C:\Users\greenblob\Documents\hantek\` in PowerShell. The `hantek6254` uv
environment has `numpy` and `pyusb`. The script appends the FNIRSI host library and the
FNIRSI venv (`pyserial`) to `sys.path`; it installs nothing.

```powershell
uv run --project hantek6254 python -I -B .llm\instruments\crosscheck\crosscheck.py <command>
```

Inputs come from `data\` (frozen; see §3). All output goes to `.llm\scratch\crosscheck\`. A
run becomes an input only by `gaincheck --keep` or by a copy that a stage plan names.

| Command | Time | What it does |
|---|---|---|
| `info` | 15 s | FNIRSI status, state, tables; saves `data\fnirsi-before.json` only if it does not exist (a stage plan must name a new "before" state). Hantek ID and calibration files. |
| `dc` | 25 min | Pass M (meter mode): meter and Hantek CH1–CH4 at 56 levels (8 Hantek ranges, ±2.0 V), meter drift, generator sweep −3.4 to +3.4 V. Pass S (scope mode): Hantek again (repeat check), FNIRSI CH1, CH2 on ranges 0–9. Writes `dc.csv`, `dc.json`, `dc-fit.csv` to scratch; the other commands use `data\dc-fit.csv` until a stage plan copies the new one there. |
| `dc --resume` | 7 min | Pass S FNIRSI part only, with the pass M rows of `dc.json` (scratch, else `data\raw\`). |
| `dc --quick` | 2 min | Smoke run (2 Hantek ranges, FNIRSI range 6). Writes `dc-quick*`, not the results. |
| `dcfit` | 2 s | The fits again from `dc.json` (scratch, else `data\raw\`). No USB. |
| `load` | 4 min | Node voltage (Hantek) at −3.4 to +3.4 V with the FNIRSI in meter mode, then scope mode. |
| `amp` | 3 min | Generator amplitude: square 0.05 Hz, meter plateaus (0.5–1.5 V); Hantek plateaus at 100 Hz (0.5–3 V). |
| `match` | 30 s | Channel against channel: sine 1 kHz 1 V and DC −1, 0, +1 V. |
| `rolloff` | 1 min | Sine 1 V, 1 kHz to 25 MHz, Hantek CH1 and FNIRSI CH1, in dB. |
| `clock` | 1 min | Sine 1 and 10 kHz: frequency by each clock, ratio in ppm. |
| `export [--exclude N]` | 2 s | No USB. `volts-cal.json` from `data\dc-fit.csv` and `data\gaincheck-run*.csv` (mean; a channel path that failed in a run is not used), and the generator trim from
`dc-fit.csv`, `amp.csv`, `clock.csv`; 2, 5 mV/div from `data\gaincheck-small-run*.csv` when one exists (`--exclude N`: none for channel N). The old file goes to `volts-cal.json.bak`. |
| `gaincheck --small [--coarse C] [--keep]` | 4 min | Stage 145: 2, 5, 10 mV/div; levels centred on the screen centre, 7 up then 7 down, 3 s settle. At 2 and 5 mV/div each level is also captured at 10 mV/div: `raw_factor_ref` (transfer), which `export` uses. `--keep`: `data\gaincheck-small-run<N>.csv`. `--coarse C`: coarse code C at 2 mV/div for the session; no `--keep`. |
| `gaincheck [--exclude N] [--keep]` | 4 min | Meter mode. 12 Hantek ranges, 7 levels each; volts of the product `decode()` with the file against the meter. Writes `gaincheck.csv` and `gaincheck-points.csv` to scratch. `--keep` copies a complete run to `data\gaincheck-run<N>.csv` and `data\raw\gaincheck-points-run<N>.csv` (N = next number), so that `export` uses it. |
| `gentrim [--meter-square]` | 7 min | Stage 140. With the trim of `volts-cal.json`: meter DC at 9 levels (−1.8 to +2.6 V, ±(0.5 % + 2 mV)), square 0.05 Hz 0.5–1.5 V (plateau medians, ±1 %; CH1 captured every 0.5 s); FNIRSI in scope mode: CH1 square 100 Hz 0.5–3.5 V (plateau means, ±1.5 %), offset ±3.0 V from the 0 V level, frequency 1, 10 kHz (±20 ppm). `--meter-square`: that part only. Writes `gentrim.csv`, `gentrim-meter.csv`. |
| `restore` | 15 s | FNIRSI settings back to `data\fnirsi-before.json`, Hantek generator off. |

`amp`, `match`, `rolloff`, `clock`, `load`, and `export` need `data\dc-fit.csv`.

Each command (not `dcfit`, `export`) opens both units, and in a `finally` puts the FNIRSI
settings of `data\fnirsi-before.json` back and switches the Hantek generator off. The last
line is `N of M PASS`; exit code 0 = all PASS.

## 5. How to add a check

* Files: `bench.py` (the helpers below), `crosscheck.py` (subcommands of stage 130 and
  `COMMANDS`), `gain.py` (`export`, `gaincheck`). Keep each file ≤ 40 KB; put a new group
  of subcommands in its own file and import it next to `COMMANDS`.
* Add a subcommand: a `cmd_<name>()` that calls `session(body)`, and an entry in
  `COMMANDS`. `body(dev, scope, results)` gets the FNIRSI `Device`, the Hantek
  `Scope` (`open_hantek()`: zero trim and gain match only; no volts correction or generator
  trim (raw codes)), and a list for `check()`.
* Helpers: `hantek_generator()` (wave, frequency, amplitude = peak, offset), `hantek_codes()`
  (mean code of CH1–CH4), `hantek_frames()` (raw codes), `enter_meter()` and
  `meter_readings()` (new normal DC readings), `fnirsi_scope()` (mode, range, timebase, Auto,
  run), `fnirsi_frames()` and `fnirsi_counts()` (new captures after `head_skip`),
  `load_fits()`, `hantek_fit()`, `fnirsi_fit()` (gains from `dc`), `write_csv()`.
* Write output only in `.llm\scratch\crosscheck\`. `data\` holds frozen inputs only: a
  command never writes there, except `gaincheck --keep` and the `info` "before" state.
  Record a result that matters in the `.llm` records of your own project, and tell the user.

## 6. Rules

FNIRSI unit (reference §70, and what stage 130 found):
* Write nothing in the FNIRSI workspace. No firmware, flash, `update`, `fwload`, `fwapply`,
  `backup`, IAP, DFU, or shell lines.
* One program at a time on the serial port (2E3C:5740). Before a run, ask the user that no
  FNIRSI GUI, `openscope` command, or FNIRSI agent uses the unit. Never rebind the port
  with Zadig.
* Meter and scope readings need different modes (meter, scope). A script reads them in
  separate passes; check with the Hantek channels that the source did not move.
* Records stop while a FNIRSI channel is at count 0 (clipped low), also in Auto with Run.
  `fnirsi_frames()` has a 4 s timeout, and `fnirsi_counts()` then marks the level clipped.
* Range 0 clips at count 227, not 255. Treat ≥ 226 as clipped.
* Poll `waveform()` at 0.2 s or slower.
* `set_vdiv()` channel is 1 or 2.
* The FNIRSI mode loads the node (§3). Compare the passes with the Hantek channels.

Hantek scope:
* Never write the EEPROM (`dsoSetDDSCali` or any calibration write).
* The generator output stays on after a script closes the scope. Switch it off (`restore`
  does).
* One program at a time on the scope: close the hantek6254 GUI before a run.

## 7. What the meter reference is worth

The FNIRSI meter (SD7502) is specified at ±(0.5 % + 3 counts) on DC volts, 0.1 mV steps
below 2 V. No outside reference has checked it. Give each result as "against the 2C53T
meter, ±0.5 %". Its noise and drift are much smaller (stage 130: noise 0.00–0.05 mV,
drift 0.2 mV in 10 minutes). A precision voltage reference on the node would make the
results absolute; ask the user if you need that.
