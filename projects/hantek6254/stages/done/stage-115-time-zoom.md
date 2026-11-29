# Stage 115 — Zoom and scroll on the time axis

**Status:** COMPLETE
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `systems/gui.md` §Files, §Inputs and outputs (Plot, Cursors, `open_record`), §Notes.
* `specifications.md` §20 (verification command).
* `testing.md` §20 (`tests/test_gui.py`), §30 (`guilive`).
* `invariants.md` (I-03, I-04).

## Objective

The user can see all of a captured record, not only the 10 divisions of time/div. The mouse
wheel zooms the time axis, and a drag scrolls it. One action goes back to the time/div view.

Why: depth sets the sample rate, not the time span (`timebase_rate()`). When the rate is at
the maximum (fast time/div), a larger depth gives a record that is longer than the screen.
Now the part outside the 10 divisions cannot be seen, because the plot mouse is off
(`window.py`, `setMouseEnabled(x=False, y=False)`). The user asked for zoom and scroll on
2026-11-28 and accepted this design.

## Not in this stage

* Zoom or scroll of the voltage axis. It stays at ±5 div.
* Measurements of the visible part only. The table still measures the full record.
* A depth that sets the time span (fixed rate). The user chose zoom.
* An overview bar of the full record, sample dots at high zoom, or a zoom by rectangle.
* A change of the settings sent to the scope. Zoom is view only, like the vertical position.

## Deliverables

* `src/hantek6254/gui/window.py`: x mouse on, y off; x limits; wheel zoom; drag scroll;
  double-click and a "Reset zoom" button; ticks and axis label for the zoomed view.
* If the logic is more than a few lines: `src/hantek6254/gui/view.py` with pure functions
  (limits, ticks, zoom factor), unit tested without a window.
* `src/hantek6254/gui/cursors.py`: time lines use the visible range, not centre ± 5 div.
* Tests in `tests/test_gui.py` (and `tests/test_controls.py` or a new test file for
  `view.py`).
* README: a short "Zoom and scroll" part in the GUI section.
* `.llm`: `systems/gui.md`, `testing.md`, `measurements.md` row, `decisions.md` §120 if a
  design choice is made in the run.

## Initial plan

1. Baseline: `uv run pytest -q` in `hantek6254\`.
2. Plot mouse: `setMouseEnabled(x=True, y=False)`. Keep the context menu off. Left drag on an
   empty part of the plot scrolls the time axis. The wheel zooms the time axis around the
   mouse pointer (pyqtgraph `ViewBox` default). Stop the right drag from changing the scale,
   or let it zoom x only; choose one and record it. ASSUMPTION: a drag that starts on the
   trigger level line or on a cursor line moves that line and does not scroll (pyqtgraph
   gives the event to the line first). Check it in a test.
3. Limits: `ViewBox.setLimits(xMin, xMax, minXRange, maxXRange)`. The x range stays inside
   the union of the time/div window (centre ± 5 div) and the time span of the last capture
   (`wave.time[0]` to `wave.time[-1]`). Smallest span: 20 sample periods of the last capture
   (or of the settings if there is no capture). Update the limits at each new capture, at a
   replay, and at each control change.
4. Ticks and label: the visible span divided by 10 gives the time per division of the view.
   Put 11 labelled ticks at the view divisions (`format_seconds`). The axis label shows the
   time/div of the setting and, when zoomed, the zoom factor, for example
   `Time (50 µs/div, zoom ×4.0)`. Update them on `sigXRangeChanged`.
5. Reset: a double-click on the plot, and a "Reset zoom" button next to Single, set the view
   to centre ± 5 div of the setting. A change of time/div or of the horizontal position
   also resets the view. Other control changes (V/div, depth, channels, trigger) keep the
   view and clamp it to the new limits. A new capture keeps the view (live trace stays
   zoomed). A replay (`open_record`) resets the view.
6. Cursors: `Cursors.set_view` gets the visible x range. Time lines that are outside the view
   move into it, as now. The readout is the same.
7. The level line and the dashed time-0 line work as before at any zoom.
8. Unit tests (offscreen): wheel event on the plot viewport zooms in and out around the
   pointer and stops at the limits; drag scrolls and stops at the record ends; the y range
   stays ±5; double-click and the button reset; time/div change resets, V/div change keeps;
   a frame during Run keeps the zoom; a replay resets; ticks and label at zoom ×1 and ×4;
   the level line drag still sets the level; device calls stay in the worker (I-04).
9. Real scope (the user): 1 channel, 50 ns/div, depth 65536 (1 GSa/s, record longer than the
   screen). Zoom out to see the full record, scroll, zoom in on an edge, reset. Run with zoom.
   Check that the frame rate during Run does not drop by more than 2 frames/s at depth 4096.
10. Verification, I-03 (USB blocked), I-01 grep. Docs.

## Acceptance criteria

* [x] The wheel zooms the time axis around the mouse pointer. The voltage axis does not move.
* [x] A drag on an empty part of the plot scrolls the time axis. A drag on the level line or
      a cursor line moves that line only.
* [x] The view cannot pass the ends of the record (or the time/div window, if larger) and
      cannot be smaller than 20 sample periods.
* [x] Double-click and "Reset zoom" show centre ± 5 div of the setting. A time/div or
      horizontal position change resets the view; a live frame and a V/div change keep it.
* [x] The axis ticks and label follow the zoom (time per view division and zoom factor).
      Time cursors stay usable in the zoomed view. (Ticks are at 1-2-5 steps, see run log.)
* [x] On the real scope, a record longer than the screen can be seen from end to end. (User
      confirmed.) The Run frame rate at depth 4096 stays within 2 frames/s of before (28.3).
* [x] Unit tests cover zoom, scroll, limits, reset, ticks, and the line drags. Verification
      command passes, also with USB blocked (I-03). I-01 grep has no match.
* [x] Docs updated (README, `systems/gui.md`, `testing.md`, `decisions.md` §120).

## New corrections

## Run log

### Run 2026-11-28 (claude-opus-5-5)

* **Did:** Steps 1–10. `gui/view.py` (limits, ticks, label); `window.py`: x mouse on,
  `setLimits`, `reset_zoom()`, "Reset zoom" button, double-click, `_on_view_range()`;
  `cursors.py`: `set_view(view, scales, offsets)`. `tests/test_zoom.py` (9 tests, real Qt
  wheel and mouse events on the viewport). README "Zoom and scroll". Rendered zoomed views
  offscreen and looked at them.
* **Deviations from the initial plan:** (1) Right drag: kept the pyqtgraph x zoom (step 2
  choice). (2) Zoomed ticks are at 1, 2, 5 × 10^n steps (at most 10 per view), not 11 ticks
  at view tenths: tenths far from 0 need up to 7 digits. The label shows the step
  (`20 ns/tick`). (3) Cursors: the pair moves into the view only when neither line is in it
  (was: when one line leaves). Else a zoom on one line moved the pair. (4) The tests are in a
  new `tests/test_zoom.py`, not `tests/test_gui.py`. (5) The test fixture turns the pyqtgraph
  `mouseRateLimit` off; it dropped the fast test moves.
* **Verification:** 257 passed in 7.48 s. I-03: 257 passed with `usb.core.find` finding no
  device. I-01 grep: no match. `guilive` 12 of 12 PASS (Run 28.3 frames/s), `guishot` PASS.
  User mouse check on the scope (CH1, 50 ns/div, depth 65536): all OK.
* **Stopped because:** complete.

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

* The legend shows an eye icon for each channel that is off (older than this stage).
* Measurements of the visible part only, if the user asks.

## Open questions
