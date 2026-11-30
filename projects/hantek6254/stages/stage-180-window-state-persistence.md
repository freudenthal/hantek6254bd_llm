# Stage 180 — Save and restore the window state

**Status:** NOT STARTED
**Updated:** 2026-11-29
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `todo.md`, `corrections.md` (C-01).
* `decisions.md` §140 Generator panel, and the last section (to copy its form). Read these
  sections only.
* `systems/gui.md` "Inputs and outputs": the items `MainWindow(...)`, "Defaults",
  `ControlPanel.changed`, "Generator row", "Cursors group" and `main(argv)`.
* `testing.md` §10.
* The run log of stage 170 (`stages/done/`): what changed in `window.py` and `app.py`
  (`main()` now sets up the log and `sys.excepthook`).
* Product. Read these parts before you edit. The line numbers are from 2026-11-29, before
  stages 140–170; find the code by name.
  * `gui/controls.py` constants (22–33), `ControlPanel.__init__()` (100–120), `_refresh()`
    (254–288), `set_values()` (145–160).
  * `gui/window.py` `__init__()` (72–114), `_build_ui()` (`Cursors`, `GeneratorPanel()`,
    147–148), `closeEvent()`.
  * `gui/app.py` `main()` (100–114). `gui/generator_panel.py` `DEFAULT` (27),
    `GeneratorPanel.__init__()`. `gui/cursors.py` `MODES` (11–12), `mode_box`.
  * `device/generator.py` `GeneratorSettings.validate()`. `analysis/records.py`
    `Record.save()` (135–146). `device/calibration.py` `default_trim_path()` and the shared
    atomic save of stage 150.
* Boot read: about 30 KB of 40 KB (readme, todo, corrections, this file, and the sections and
  run log above).

## Objective

Keep the user's setup between runs of the application. Now (2026-11-29) every start uses the
defaults: `app.py:104-110` builds `MainWindow` with no settings and calls
`resize(1400, 760)`; `window.py:85` sets `folder = Path.home()`; `controls.py:111-113` sets
position 0 and offsets 0 and has no constructor argument for them; the generator panel starts
from `DEFAULT` (`generator_panel.py:27`). A user with ×10 probes reads volts 10 times low after
each start until they set the probe again.

After this stage, the window of the real scope saves its state at close in
`%LOCALAPPDATA%\hantek6254\window-state.json` (next to the calibration files) and restores it
at start. Keys: `version` (1), `enabled`, `ranges`, `coupling`, `probes`, `offsets`,
`position`, `timebase`, `depth`, `source`, `falling`, `level`, `auto`, `generator` (wave,
frequency, amplitude, offset, duty; `enabled` always false), `cursor_mode`, `folder`,
`geometry` (base64 of `saveGeometry()`). The generator output is off at each start
(decision §140).

## Not in this stage

* `--simulated`: it reads and writes no state file.
* The instruments (`guishot`, `guilive`, `genpanel`) and `test_gui.py` build `MainWindow()`
  with no state path: no state file. Do not edit an instrument.
* The cursor channel and cursor positions, the zoom view, the last capture, the replay.
* QSettings or the registry.
* The README text for the file (stage 210 documents `window-state.json`).
* A "Reset settings" menu item (optional fix).
* Any USB access or bench run.

## Deliverables

* Product (5 files) and `decisions.md` (6 counted files):
  * `gui/state.py` (new): `STATE_VERSION = 1`; `WindowState` (frozen dataclass, the keys
    above); `default_state_path()` = `default_trim_path().with_name("window-state.json")`;
    `load(path) -> (WindowState | None, message | None)`; `save(state, path)`, atomic (the
    shared helper of stage 150 if it is public, else the `Record.save()` pattern).
    `load()` checks: ranges in `RANGES`, probes in `PROBES`, coupling "DC" or "AC",
    timebase in `TIMEBASES`, at least one channel on, depth in
    `depths_for(lane_count(channels))`, source on an enabled channel, `|offset|` ≤
    `DIVISIONS_Y`, `|position|` ≤ `POSITION_LIMIT`, `|level|` ≤ 5 × range × probe of the
    source, generator `GeneratorSettings(..., enabled=False).validate()` and frequency ≥
    `FREQUENCY_MIN`, cursor mode in `MODES`, geometry valid base64. One bad value: `None`
    (all defaults) and a message that names the file and the key. `load()` never raises
    (catch `OSError`, `ValueError`, `KeyError`, `TypeError`).
  * `gui/controls.py`: `ControlPanel(..., position=0.0, offsets=(0.0,) * 4)`. The defaults
    and the behaviour do not change.
  * `gui/window.py`: `MainWindow(..., state_path=None)`.
    * With a path: load before `ControlPanel` is made. Use the values for settings, trigger,
      probes, timebase, level, position, offsets, `GeneratorPanel(settings)`, cursor mode,
      folder (the saved folder if it exists, else `Path.home()`) and size (the saved
      geometry, else 1400 × 760). A load message goes to `message_label` and to the log
      (WARNING).
    * `window_state()` makes a `WindowState` from the widgets, with generator
      `enabled=False`.
    * `closeEvent()`: with a path, save before `shutdown()`. An `OSError` goes to the log; the
      close continues with no exception.
    * With no path: no read and no write.
  * `gui/app.py`: the real scope gets `MainWindow(..., state_path=default_state_path())` and
    no `resize()` (the window sets its size). `--simulated`: no state path,
    `resize(1400, 760)` as now.
  * `tests/test_state.py` (new): AC1–AC6.
  * `decisions.md`: a new section with the next free number, "Window state: one JSON file
    next to the calibration files, output off at start". Stage 140 plans §170, so §180 is
    expected.
* Records (not counted, as in stage 140): `systems/gui.md` (only the sentence "The values
  are not saved between runs." and the `main(argv)` item; stage 210 rewrites the file),
  `todo.md`, this file.

## Initial plan

1. Boot. Confirm in `todo.md` that stage 170 is COMPLETE (both stages edit `window.py` and
   `app.py`). If not, stop and ask the user. Baseline `uv run pytest -q` in `hantek6254\`.
   Record the count and time. Record whether `%LOCALAPPDATA%\hantek6254\window-state.json`
   exists, and its time stamp (`Get-Item`).
2. `state.py` with tests: round trip, atomic save, bad files and bad values.
3. `controls.py` constructor arguments. `test_controls.py` passes unchanged.
4. `window.py`: `state_path`, `window_state()`, the save in `closeEvent()`. Tests: restart,
   generator off, folder, cursor mode, geometry, no path gives no file.
5. `app.py`. The FakeWindow test with `LOCALAPPDATA` at `tmp_path`.
6. `uv run pytest -q`; the same with `usb.core.find` patched to raise (I-03); the I-01 grep.
   Run `guishot` (offscreen, no scope). Then check the state file of step 1 again.
7. The `decisions.md` section. Records. Commit the product, then `.llm`. Do not push.

## Acceptance criteria

* [ ] A `WindowState` saved and loaded in `tmp_path` keeps every field (the keys in
      Objective); the file has `"version": 1`. A save that fails (`os.replace` patched to
      raise) leaves the old file byte-identical (tests).
* [ ] A file that is not JSON, `[]`, `null`, an unknown version, a probe not in `PROBES`, a
      range not in `RANGES`, or a source on an off channel gives `None` and a message with
      the path. `MainWindow` then starts with the defaults and logs a WARNING; no exception
      (parametrized test).
* [ ] Restart: in `MainWindow(state_path=p)` set CH2 probe ×10, CH3 off, 2 ms/div, position
      1.5 div, CH1 offset +1.0 div, trigger CH2 falling 0.5 V Normal; close. A second
      `MainWindow(state_path=p)` shows the same values in `ControlPanel` (probe box "×10")
      and the worker has them at open (`worker.settings`, `worker.probes`) (test).
* [ ] A file with generator `"enabled": true` gives a panel with the output off, and the
      worker gets `enabled=False` at open (test). Decision §140 holds.
* [ ] The folder comes back when it exists, else `Path.home()`. The cursor mode comes back.
      The saved geometry comes back: the window size after the restart equals the saved
      size (tests, offscreen).
* [ ] `app.main([])` with `LOCALAPPDATA` at `tmp_path` and a FakeWindow passes
      `state_path` = `tmp_path/hantek6254/window-state.json`; `--simulated` passes none.
      `MainWindow()` with no path reads and writes no file (test). `guishot` PASS, and after
      it the real `window-state.json` is absent or has the time stamp of step 1.
* [ ] `decisions.md` has the new section: the file, its keys and version, output off at
      start, no file for `--simulated` and for a window with no path, a bad file gives the
      defaults.
* [ ] Verification passes: pytest count and time, I-03, I-01. `test_controls.py` and
      `test_gui.py` pass with no change.

## New corrections

## Run log

## Mandatory actions for the next run

* Do steps 1–7. Open no USB device. Do not run `guilive` or `genpanel`: they open the scope.
* Never write the user's real file in a test. Every state path in a test is in `tmp_path`.
  Every test that calls `app.main()` sets `LOCALAPPDATA` to `tmp_path`, keeps
  `sys.excepthook` with monkeypatch, and removes the `launcher.log` handlers after (stage 170
  `main()` sets up both).
* `MainWindow` with no `state_path` must stay free of files. The instruments and
  `test_gui.py` build it so. If a user probe of ×10 reached `guilive`, its volts checks
  would fail.
* Check every value before `ControlPanel` gets it. `_refresh()` calls `RANGES.index`,
  `PROBES.index`, `depths.index` and `sources.index`; each raises `ValueError` for an
  unknown value (`controls.py:263-279`).
* Do not use the name `self.state`: it is the acquisition state (Stopped, Running). Use
  `state_path` and `window_state()`.
* Save the generator `enabled` as false and force it to false at load.
* `closeEvent()` must not raise. The stage 170 hook would show an error box at each close.
* The section number in `decisions.md`: run `grep -n "^## " decisions.md` and take the next
  free number in tens. Do not renumber.
* ASSUMPTION: `restoreGeometry()` works on an offscreen window that is not shown. If not,
  show the window in the test (as `tests/test_zoom.py` does).

## Optional fixes

* A File menu item "Reset settings": delete the file and restore the defaults.
* Save the cursor channel.

## Open questions

* At close the window saves the values that it shows, also after a replay (then the record's
  settings). If the user wants the last live settings, change `window_state()`.
