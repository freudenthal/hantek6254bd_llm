# hantek6254 — backlog

**Role:** stages that are not written yet. One line each.
**Cap:** 6 KB.
**Updated:** 2026-12-03 (backlog review: 220, 230, 250 written; rows in priority order)

Priority: wrong data with no message first, then checks that can pass by chance, then
usability, then tools. Rows marked *user* need a user decision or action first; *bench*
needs the scope cabled by the user.

| Planned number | Title | Why it is needed | Depends on |
|---|---|---|---|
| 300 | Frame flow and single instance | A record takes the trigger and timebase of its arrival, not of its arm: a frame in flight during a control change is saved with wrong settings. Merge queued frames in `_on_frame`. A lock file so a second start does not loop on the Zadig hint. | 230 |
| 320 | Small product cleanups | Refuse a NaN generator offset. Rename transport `unknown_info` to `dds_info`. `write_csv` uses `codes_to_volts` and saves atomically. Remove the `measure.py` no-op line and `GainMatch.extra_factor`. | 230 |
| 390 | `guilive --replug` check (*bench*) | Step 13a passes on any left-over `Trying again` message: in stage 200 run 2 a USB drop before the ACTION line made 13a PASS with no pull. Check a new `closed` after the ACTION line; also the calibration label after a reconnect. | none |
| 260 | Reconnect while Stopped, resume Run (*bench*) | Stage 080 leftovers: an unplug while Stopped is not seen; a reconnect always ends in Stopped; one bulk-read error stops Run. One `guilive --replug` while Stopped. | 390 |
| 270 | Shortcuts and trigger wait state | No keys for Run, Stop, Single, Reset zoom. Normal mode with no edge shows no "Waiting for trigger". Add actions, the wait state, and an optional Force. | 230 |
| 350 | Volts correction in the product | Only a `.llm` instrument can make `volts-cal.json` (README: "no command"). Add `hantek6254 --volts-cal` with typed meter readings. | 230 |
| 290 | More measurements | Duty, + and − width, 10–90 % rise and fall; mean and RMS over whole periods (finding measure-mean-rms-partial-period); the stage 120 note "ramp 0.9 no frequency". | 230 |
| 280 | Save and copy the screen image | No way to save or copy a picture of the plot and the table. Add File > Save image and Edit > Copy image. | 230 |
| 410 | Hardware trigger position | Stages 080–100 leftover: the trigger is always at the record centre; a horizontal position lowers the rate. cmd `0x10` before and after values would keep the rate. | 300 |
| 310 | GUI polish | Hide the legend of an off channel, shorten the Replay label, ground marker, remove repeated view updates, trim `window.__all__`. | 230 |
| 330 | Instrument tidy | `crosscheck`: explicit imports, `dont_write_bytecode`, `info` shows the volts and trim status. Move the meter plateau and clock-pair code that `amp`, `clock` and `gentrim` share into `bench.py`. `gain.capture_means` on `hantek_frames`. A public wrapper for `_phase_amplitudes`. | none |
| 340 | CPU and render cost | The CPU load is not measured. Measure it at 4 × 4096, 4 × 16384, and Normal mode with no trigger, with antialias and pen width on and off. Change the poll only if the numbers are high. | none |
| 370 | Averaging | The record format has average data. An Average 1–64 control lowers random noise on small repeating signals. | 290 |
| 400 | AC low-frequency corner (*bench*) | Stage 200 `--ac` gives only the 1 kHz tilt (0.11 %). A corner sweep needs the generator on CH1 in AC. | none |
| 240 | Lint and type tooling (*user*) | ruff (E, F, W, I, B, UP), mypy on `device`, `acquisition`, `analysis`, `usb`, pytest strict markers. It would have found G-16. It changes the dev dependencies and the verification command: the user decides. | 230 |
| 360 | Upstream record compatibility (*user*) | Stage 135 ASSUMPTION: does hantek6254bd-mac refuse the `gains` key (and the stage 250 key)? Needs the user's permission to fetch the upstream code. Then save in the upstream format or document the difference. | 250 |
| 380 | Python 3.12 patch update (*user*) | The venv runs CPython 3.12.0. The user installs a current 3.12.x, recreates the venv, and runs the suite and `guishot`. | none |

Done-stage leftovers, triage of 2026-12-03: `ruff` (stages 010, 150) → 240. Read pyhantek
and hantek6004 (stage 020): dropped, the two main sources answered every section.
`pnputil /remove-device` for the old port record (stage 030): a user option in
`specifications.md` §43, no stage. Meter against an outside reference (stage 130): G-24 in
stage 220, no stage (no reference on the bench). FNIRSI counts-per-volt file format (stage
130): dropped, a question for the FNIRSI workspace. Hardware trigger position (stages
080–100) → 410. G-21 (no state kept between runs): closed by stage 180.
