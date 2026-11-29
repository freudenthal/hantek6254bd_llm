# Stage 110 — Launcher

**Status:** COMPLETE
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `systems/gui.md` (start-up, `main()`).
* `specifications.md` §20 (verification command).
* `testing.md` (`tests/test_gui.py`).
* `invariants.md` (I-01, I-03, I-04).

## Objective

Start the application with one click on Windows, with no console window: a desktop shortcut
and a Start menu entry with an icon. If the application cannot start, the user sees the
cause in a message box and in a log file, not in a console that is not there.

## Not in this stage

* A frozen executable or an installer (PyInstaller, MSIX). They need extra downloads. Record
  the choice in `decisions.md`.
* File association for `.hk6254` records.
* A single-instance lock (a second window shows "No device" because the scope is busy).
* GUI menu entries for `--zero-cal` and `--gain-cal`.

## Deliverables

* `pyproject.toml`: a GUI entry point `hantek6254-gui` (uv makes a windowless `.exe`).
* `src/hantek6254/gui/app.py`: `gui_main()` with a log file
  (`%LOCALAPPDATA%\hantek6254\hantek6254.log`) and a message box for an error at start;
  `--install-shortcut` and `--remove-shortcut`.
* `src/hantek6254/gui/icon.py` (or in `app.py`): the application icon drawn with Qt; the
  window uses it; the install writes it as `.ico` next to the log.
* Tests in `tests/test_gui.py`. README section "Start with one click".

## Initial plan

1. Baseline: `uv run pytest -q`.
2. Add the GUI entry point. `uv sync` and check that `.venv\Scripts\hantek6254-gui.exe`
   exists and starts with no console.
3. `gui_main()`: log to the file (rotating, small), catch an error at start and in Qt slots
   (`sys.excepthook`), show a message box with the log path. Normal start: same as `main()`.
4. Icon: draw it (trace on a screen) at 16–256 px; set the window icon; write the `.ico`.
5. `--install-shortcut`: write the icon, then make `Hantek 6254BD.lnk` on the desktop and in
   the Start menu Programs folder (target `hantek6254-gui.exe` of the running environment,
   working folder the project). Use PowerShell `WScript.Shell` with the paths in environment
   variables, not in the command text. `--remove-shortcut` deletes the two files. Unit tests
   with the subprocess call replaced.
6. Hardware and desktop: run `--install-shortcut`, start from the shortcut, check the window,
   the icon, and no console; start with the scope unplugged; check the log.
7. Verification, I-03, I-01. Docs.

## Acceptance criteria

* [x] `uv sync` makes `hantek6254-gui.exe`; it starts the window with no console window.
* [x] `uv run hantek6254 --install-shortcut` makes the desktop and Start menu shortcuts with
      the icon; a click starts the application with the scope (live trace). (User confirmed.)
* [x] `--remove-shortcut` removes both. A second install replaces them with no error.
* [x] An error at start shows a message box and writes the traceback to the log file. (Unit
      tests; on the PC only the normal start and exit were logged.)
* [x] The command line `uv run hantek6254` works as before (all options).
* [x] Unit tests cover the log set-up, the error box, the icon, and the shortcut commands.
      Verification command passes, also with USB blocked (I-03). I-01 grep has no match.
* [x] Docs updated (README, `systems/gui.md`, `decisions.md`).

## New corrections

## Run log

### Run 2026-11-28 (claude-opus-5-5)

* **Did:** Steps 1–7. `[project.gui-scripts] hantek6254-gui`; `gui/launcher.py` (icon drawn
  with Qt, `.ico`, rotating log, error box, task bar ID, shortcuts through PowerShell
  `WScript.Shell`); `gui_main()`, `--install-shortcut`, `--remove-shortcut` in `app.py`;
  `tests/test_launcher.py`. Installed the shortcuts on this PC (they stay installed). README
  "Start with one click"; the README status list was out of date and is corrected.
* **Deviations from the initial plan:** the icon is in `launcher.py` with the other launcher
  parts (no `icon.py`). Tests are in a new `tests/test_launcher.py`, not `tests/test_gui.py`.
* **Verification:** 248 passed in 6.01 s. I-03: 248 passed with `usb.core.find` patched.
  I-01 grep: no match. Shortcut start: `pythonw`, window "Hantek 6254BD — USB", log start
  and "Exit 0". The user confirmed no console, the icon, and a live trace. Remove, remove
  again ("No shortcut found."), and install again: OK.
* **Stopped because:** complete.

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

## Open questions
