# Stage 125 — Generator panel in the window

**Status:** COMPLETE
**Updated:** 2026-11-29
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `systems/gui.md` §Files, §Threads and signals, §Inputs and outputs (side panel), §Notes.
* `systems/device.md` §Signal generator (stage 120): `Scope.set_generator()`, `GeneratorSettings`.
* `specifications.md` §20 (verification command).
* `testing.md` §20 (`tests/test_gui.py`, `tests/test_generator.py`), §30 (`gencheck`).
* `invariants.md` (I-03, I-04).

## Objective

The user sets the signal generator in the window: wave, frequency, amplitude, offset, duty,
and output on/off. The worker thread sends the settings to the scope (I-04). Stage 120 gave
`Scope.set_generator()`; now only Python code can use it.

## Not in this stage

* Arbitrary waves, noise, burst, sweep, AM or FM.
* A correction of the amplitude and offset errors (G-12). The panel sends the set values.
* Save of the panel values between application runs (the app saves no settings now).
* A generator signal in the simulated device. The simulator only stores the settings.

## Deliverables

* `src/hantek6254/gui/generator_panel.py`: `GeneratorPanel` (group box) and pure helpers
  (SI text of a frequency, 1-2-5 steps), unit tested without a window.
* `gui/worker.py`: slot `set_generator(GeneratorSettings)`; send at open and after a
  reconnect; output off at shut-down.
* `gui/window.py`: the panel in the side panel, signal `request_generator`.
* Tests: `tests/test_generator_panel.py`.
* Hardware check: `.llm/instruments/genpanel/genpanel.py` (window offscreen, real scope, Gen
  Out on CH1).
* README: GUI part of "Signal generator". `.llm`: `systems/gui.md`, `testing.md`,
  `measurements.md`, `decisions.md` §140.

## Initial plan

1. Baseline: `uv run pytest -q` in `hantek6254\`.
2. Panel "Signal generator" under Cursors. Rows: Wave (Sine, Square, Ramp, DC) and an
   "Output" toggle button; Frequency; Amplitude (Vpp) and Offset; Duty (%).
   * Frequency: a spin box that shows and reads SI text (`1 kHz`, `2.5M`, `250 m`), 0.001 Hz
     to 25 MHz. The arrows and the wheel step in a 1-2-5 sequence.
   * Amplitude in Vpp, 0 to 7 Vpp (the API value is Vpp / 2). Offset ±3.5 V. Each range
     limits the other, so that Vpp / 2 + |offset| ≤ 3.5 V. The panel cannot make settings
     that `validate()` refuses.
   * Duty 1 to 99 %: on for Square and Ramp only. Amplitude: off for DC (the offset is the
     DC level).
   * Spin boxes: no keyboard tracking (a value goes when the user presses Enter or leaves).
   * Defaults: Sine, 1 kHz, 2 Vpp, 0 V, 50 %, output off.
3. Each change emits `changed(GeneratorSettings)`. The window sends it on
   `request_generator` (queued) to the worker slot `set_generator`.
4. Worker: keep the last settings. With a device: `device.set_generator()`, then arm again
   at the next tick (as `configure`). Errors go through `_handle()`. No device: keep the
   settings only.
5. At each open (start and reconnect) the worker sends the panel settings. So the default
   (off) switches off an output that an earlier run left on, and the panel shows the truth.
6. Shut-down: the worker switches the output off before it closes the device. ASSUMPTION:
   the user does not expect the output to stay on after the window closes (a safer
   default; stage 120 showed that the scope keeps it on).
7. Side panel: put it in a vertical scroll area, so that it fits a 760 px window with the
   cursor readout shown.
8. Unit tests (offscreen): SI text parse and format; 1-2-5 steps; the ranges limit each
   other; Duty and Amplitude enable per wave; a change reaches the worker and the simulated
   device in the worker thread (I-04); settings sent at open and after a reconnect; output
   off at shut-down; a change during Run keeps the frames.
9. Real scope, `genpanel`: window offscreen, Gen Out on CH1. Panel sine 1 kHz 2 Vpp, square
   10 kHz 25 %, DC 1 V; check frequency, Vpp, duty, and mean on CH1. Change the frequency
   during Run: frames continue. Close: the output is off (a new `Scope` reads a flat CH1).
   Start with the output on from a script: the window switches it off.
10. The user checks the panel in the real app.
11. Verification, I-03 (USB blocked), I-01 grep. Docs.

## Acceptance criteria

* [x] The panel sets wave, frequency (SI text, 1-2-5 steps), amplitude (Vpp), offset, duty,
      and on/off. It cannot make an invalid setting.
* [x] All generator I/O is in the worker thread (test). A change during Run does not stop
      the frames.
* [x] At open and reconnect the scope gets the panel settings. At shut-down the output goes
      off.
* [x] On the real scope (`genpanel`), CH1 shows the set frequency within 0.1 %, the duty
      within 2 %, and Vpp and DC level within the G-12 limits (amplitude −10 %, offset
      +5 %).
* [x] The user confirms the panel in the real app.
* [x] Unit tests for the items above. Verification passes, also with USB blocked (I-03).
      I-01 grep has no match.
* [x] Docs updated (README, `systems/gui.md`, `testing.md`, `decisions.md` §140). (The panel
      is a row under the table, not under Cursors: see run log.)

## New corrections

## Run log

### Run 2026-11-29 (claude-opus-5-5)

* **Did:** Steps 1–11. `gui/generator_panel.py` (`GeneratorPanel`, `FrequencyBox`,
  `parse_frequency()`, `format_frequency()`, `step_125()`); worker slot `set_generator`,
  send at open, off at shut-down; window signal `request_generator`.
  `tests/test_generator_panel.py` (25 tests). `genpanel` instrument. README "Signal
  generator". Rendered the window offscreen and looked at it.
* **Deviations from the initial plan:** (1) Step 2 and 7: the panel is one row under the
  measurement table, not a group under Cursors. As a group in a scroll area it fell below
  the 760 px window (scroll range 111 px with the cursor readout), so the Output state was
  hidden. No scroll area now. (2) The frequency box is also off for DC (the frequency has no
  effect). (3) Shut-down sends off only when the output is on.
* **Verification:** 301 passed in 8.24 s. I-03: 301 passed with `usb.core.find` finding no
  device. I-01 grep: no match. `genpanel` 8 of 8 PASS (Gen Out on CH1). User check in the
  real app: all OK.
* **Stopped because:** complete.

## Mandatory actions for the next run

* None. The stage is complete. The backlog is empty: ask the user for the next stage.

## Optional fixes

## Open questions
