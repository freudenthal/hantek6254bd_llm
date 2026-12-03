# hantek6254 — backlog

**Role:** stages that are not written yet. One line each.
**Cap:** 6 KB.
**Updated:** 2026-11-29 (review of 2026-11-29)

| Planned number | Title | Why it is needed | Depends on |
|---|---|---|---|
| 220 | Records refresh II | `specifications.md` §11, §20, §30, §42, §43 stale; project `readme.md` §40 names closed G-02, G-03; a note in `decisions.md` §70 (the 2.000 V premise was wrong; the decision stays); I-02 ASSUMPTION; handbook §3 cap command to include `*.py` (then retire C-04). Triage the done-stage leftovers (ruff, pyhantek, trigger position, meter outside reference, pnputil) and the stage 130 question (a FNIRSI file format for counts per volt): keep or drop. | 210 |
| 230 | Test infrastructure | `tests/conftest.py`: offscreen, one `qapp`, `wait_until`, window teardown that flushes deferred deletes, an autouse guard on `usb.core.find` (I-03 by code, finding i03-not-enforced). One helper module, so no test imports another test file. Frame-rate cap test on a fake clock. Restore the pyqtgraph globals. Strict `FakeDevice`. | 190 |
| 240 | Lint and type tooling | ruff (E, F, W, I, B, UP), mypy on `device`, `acquisition`, `analysis`, `usb`, pytest strict markers. It would have found G-16. It changes the dev dependencies and the verification command: the user decides. | 230 |
| 250 | Clip flag at stream gain not 1024 | G-19. On the bench with 1 ADC input, find if the FPGA clamps or wraps. Then carry the clip codes in `Frame` and records. | 145 |
| 260 | Reconnect while Stopped, resume Run | Stage 080 leftovers: an unplug while Stopped is not seen; a reconnect always ends in Stopped; one bulk-read error stops Run. One `guilive --replug` while Stopped. | 170 |
| 270 | Shortcuts and trigger wait state | No keys for Run, Stop, Single, Reset zoom. Normal mode with no edge shows no "Waiting for trigger". Add actions, the wait state, and an optional Force. | 180 |
| 280 | Save and copy the screen image | No way to save or copy a picture of the plot and the table. Add File > Save image and Edit > Copy image. | 180 |
| 290 | More measurements | Duty, + and − width, 10–90 % rise and fall; mean and RMS over whole periods (finding measure-mean-rms-partial-period); the stage 120 note "ramp 0.9 no frequency". | 180 |
| 300 | Frame flow and single instance | Merge queued frames in `_on_frame`. Records keep the trigger and timebase of their arm, not of their arrival. A lock file so a second start does not loop on the Zadig hint. | 180 |
| 310 | GUI polish | Hide the legend of an off channel, shorten the Replay label, ground marker, remove repeated view updates, trim `window.__all__`. | 180 |
| 320 | Small product cleanups | Refuse a NaN generator offset. Rename transport `unknown_info` to `dds_info`. `write_csv` uses `codes_to_volts` and saves atomically. Remove the `measure.py` no-op line and `GainMatch.extra_factor`. | 200 |
| 330 | Instrument tidy | `crosscheck`: explicit imports, `dont_write_bytecode`, `info` shows the volts and trim status. Move the meter plateau and clock-pair code that `amp`, `clock` and `gentrim` (stage 140) share into `bench.py`. `gain.capture_means` on `hantek_frames`. A public wrapper for `_phase_amplitudes`. | 200 |
| 340 | CPU and render cost | The CPU load is not measured. Measure it at 4 × 4096, 4 × 16384, and Normal mode with no trigger, with antialias and pen width on and off. Change the poll only if the numbers are high. | 210 |
| 350 | Volts correction in the product | Only a `.llm` instrument can make `volts-cal.json`. Add `hantek6254 --volts-cal` with typed meter readings. | 200 |
| 360 | Upstream record compatibility | Stage 135 ASSUMPTION: does hantek6254bd-mac refuse the `gains` key? Needs the user's permission to fetch the upstream code. Then save in the upstream format or document the difference. | 150 |
| 370 | Averaging | The record format has average data. An Average 1–64 control lowers random noise on small repeating signals. | 290 |
| 390 | `guilive --replug` check | Step 13a passes on any left-over `Trying again` message: in stage 200 run 2 a USB drop before the ACTION line made 13a PASS with no pull. Check a new `closed` after the ACTION line; also the calibration label after a reconnect. | none |
| 400 | AC low-frequency corner | Stage 200 `--ac` gives only the 1 kHz tilt (0.11 %). A corner sweep needs the generator on CH1 in AC. | none |
| 380 | Python 3.12 patch update | The venv runs CPython 3.12.0. The user installs a current 3.12.x, recreates the venv, and runs the suite and `guishot`. | none |
