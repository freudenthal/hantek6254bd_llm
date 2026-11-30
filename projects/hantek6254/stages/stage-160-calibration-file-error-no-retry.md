# Stage 160 — A damaged calibration file stops the retry loop

**Status:** NOT STARTED
**Updated:** 2026-11-29
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `todo.md`, `corrections.md` (C-01, C-03).
* `known-gaps.md` G-17.
* `invariants.md` I-01, I-03, I-04.
* `systems/gui.md` "Threads and signals" (the Errors bullet). `systems/device.md` "Inputs
  and outputs" (the stage 105 paragraph: "a damaged file gives `CaptureError`").
* `stages/done/stage-150-calibration-files-device-hardening.md` Deliverables
  (`CalibrationFileError`, the load policy).
* Product: `device/scope.py` (`open()`), `device/calibration.py` (`CalibrationFileError`,
  the three `load()`), `gui/worker.py` (module text, `closed`, `open_device()`, `_lose()`,
  `_handle()`), `gui/app.py` (`scope_factory()`, `zero_calibration()`,
  `gain_calibration()`, `main()`), `gui/window.py` (`_on_closed()`, `_on_failed()`; read
  only), `tests/test_gui.py` (`make_window`, `Plug`, `FailingUsb`,
  `test_app_opens_record_argument`, the two calibration command tests), `tests/fake_usb.py`.

Boot read: about 30 KB (the `.md` files; product code is read at the step that needs it).

## Objective

A damaged `zero-trim.json`, `gain-match.json` or `volts-cal.json` is a permanent error that
the user can fix. Today `Scope.open()` turns it into `CaptureError`, a `TransportError`
(`scope.py:277-293`, `CaptureError` at line 117). `AcquisitionWorker.open_device()` sends
every open error to `_lose()` (`worker.py:106-107`), which starts the retry timer
(`worker.py:193-194`). So every 2 s the worker opens USB, wakes and resets the scope, reads
the EEPROM, and fails again, with no end (G-17). After this stage `Scope.open()` raises
`CalibrationFileError`. The worker reports it once, names the file, and does not open USB
again. The CLI calibration commands report it with exit code 1 and no traceback. A new test
covers `scope_factory()` and the USB branch of `app.main()`.

## Not in this stage

* Loading a damaged file as "no correction" with a warning. The rule of `systems/device.md`
  stays: a damaged file is refused. Only the error type and the retry change.
* A "Cal:" status label, a Retry button, or a file watch (stage 170 and backlog). After the
  user fixes the file, the user starts the application again.
* A global I-03 guard in `tests/conftest.py` (backlog 230). This stage guards only
  `test_gui.py`.
* Any change to the USB write sequence (C-02 does not apply) or to `gui/window.py`.
* The bench check of the reconnect (`guilive --replug`, stage 200).

## Deliverables

* Product (6 files):
  * `device/scope.py` `open()`: remove the three `except CalibrationError: raise
    CaptureError` wraps of the zero trim, gain match and volts correction loads. Their
    `CalibrationFileError` goes out as it is. Keep the wrap of `Calibration.from_bytes()`
    (a damaged EEPROM table stays `CaptureError`). The transport is still closed on any
    error (`except BaseException: self.close()`).
  * `gui/worker.py`:
    * `open_device()`: `except TransportError` → `_lose()` (retry, as today).
      `except Exception` → a new `_fail_open(device, exc)`: `stop()`, close the device,
      emit `closed(describe(exc))`, then `failed(text)`, and do not start `_retry`. For a
      `CalibrationFileError` the text adds "Delete the file or make it again:" and
      `exc.path`. The window then shows "No device", the buttons are off, and the message
      is "Error: ..." (`_on_failed()` replaces the "Trying again." text of `_on_closed()`).
    * The module text (Errors list) and the `closed` docstring: a permanent error at open
      gives `closed` and `failed`, and no retry.
  * `gui/app.py`: `zero_calibration()` and `gain_calibration()` also catch
    `CalibrationFileError`: print "Zero calibration failed: ..." or "Gain match failed:
    ..." (the message holds the path) and return 1. `zero_calibration()` loads the gain
    match at open; `gain_calibration()` loads the zero trim at open.
  * `tests/test_scope.py`: `test_damaged_zero_trim_raises_and_closes` expects
    `CalibrationFileError` (not a `TransportError`) and a closed transport. Add the same
    for a damaged gain match file.
  * `tests/test_volts_cal.py`: `test_damaged_file_stops_open` expects
    `CalibrationFileError` and a closed transport.
  * `tests/test_gui.py`:
    * A module autouse fixture: `monkeypatch.setattr(usb.core, "find", ...)` with a
      function that raises `AssertionError("I-03: real USB access in a test")`.
      `Transport.__init__` reads `usb.core.find` when it is made, so the patch covers every
      `Transport()` without a finder.
    * A damaged `volts-cal.json`: set `LOCALAPPDATA` to `tmp_path`, write `"{"` at
      `default_volts_path()`. The factory counts its calls and returns
      `Scope(Transport(backend=object(), finder=finder_for(scope_device()), sleep=no-op),
      sleep=no-op, **scope_factory().keywords)`. Use `retry_ms=20`.
    * A non-transport error at open: a `SimulatedScope` subclass whose `open()` raises
      `RuntimeError`, with a counting factory.
    * The two CLI commands with a damaged file: a real `Scope` on `fake_usb` with
      `gain_match_path` (zero calibration) or `zero_trim_path` (gain match) at a damaged
      file in `tmp_path`.
    * `app.main([])`: `LOCALAPPDATA` = `tmp_path`, `app.MainWindow` replaced by the
      `FakeWindow` of `test_app_opens_record_argument`, `QApplication.exec` replaced.
      The factory is never called, so no USB opens.
* Records: `known-gaps.md` (G-17 to `known-gaps-closed.md`), `systems/gui.md` (Errors
  bullet: "A failed open does the same" is now true only for a `TransportError`),
  `systems/device.md` (a damaged file gives `CalibrationFileError`), `testing.md` §20 (the
  `test_gui.py` row and count), the measurements shard, `todo.md`.

## Initial plan

1. Boot. Check that stage 150 is COMPLETE in `todo.md`. Baseline `uv run pytest -q` in
   `hantek6254\`.
2. `scope.py` `open()`: let `CalibrationFileError` out. Update the two tests and add the
   gain match case.
3. `worker.py`: `_fail_open()`, retry only on `TransportError`, the texts.
4. `app.py`: catch `CalibrationFileError` in the two CLI commands.
5. `test_gui.py`: the I-03 guard first, then the GUI, CLI and `app.main([])` tests.
6. `uv run pytest -q`; the same with `usb.core.find` finding no device (I-03); the I-01 grep.
7. Records. Commit the product, then `.llm`. Do not push.

## Acceptance criteria

* [ ] `Scope.open()` with a damaged zero trim, gain match or volts correction file raises
      `CalibrationFileError`, which is not a `TransportError`, and the transport is closed
      (the updated and the new tests). A damaged EEPROM table still raises `CaptureError`
      (`test_open_rejects_bad_signature_and_closes` unchanged).
* [ ] GUI: with a damaged `volts-cal.json` at the default path and `retry_ms=20`, the
      factory is called exactly once in 200 ms. The state label is "No device", the buttons
      are off, and the message starts with "Error:", holds the file path and "Delete", and
      does not hold "Trying again" (test).
* [ ] A `TransportError` at open still retries and reconnects:
      `test_open_error_shows_and_disables_buttons`,
      `test_window_connects_when_scope_is_connected`, `test_transport_error_closes_and_retries`
      pass unchanged. A `RuntimeError` at open gives `failed`, one factory call in 200 ms,
      and no retry (test).
* [ ] `zero_calibration()` with a damaged gain match file and `gain_calibration()` with a
      damaged zero trim file return 1, print a "failed" line that holds the path, raise no
      exception, and write no output file (tests).
* [ ] `app.main([])` with `LOCALAPPDATA` = `tmp_path` and a `FakeWindow` gives a
      `device_factory` whose `func` is `Scope` and whose keywords equal
      `{zero_trim_path: default_trim_path(), gain_match_path: default_gain_path(),
      volts_cal_path: default_volts_path()}` (test).
* [ ] `test_gui.py` has the autouse `usb.core.find` guard, and all its tests pass with it.
* [ ] Verification passes: pytest count and time, I-03, I-01.
* [ ] Records updated; G-17 closed.

## New corrections

## Run log

## Mandatory actions for the next run

* Stage 150 must be COMPLETE first: it adds `CalibrationFileError` (a `CalibrationError`
  with `path`) and the shared load policy. If it is not, stop and ask the user.
* The line numbers in this file are from commit `e011c2e` (stage 135). Stages 140 and 150
  move them. Find the code by name.
* No bench. Do not open USB. Every new test uses `SimulatedScope` or a `Scope` on
  `fake_usb` with `finder_for(...)`. Never call the factory of `scope_factory()` as it is.
* The file budget is full (6 files). Do not edit `gui/window.py`: the worker gets the window
  state with the signals that exist (`closed`, then `failed`). Both are queued signals from
  the worker thread, so they arrive in order.
* Retry only on `TransportError`. `CaptureError` is a `TransportError`, so a damaged EEPROM
  table at open still retries. ASSUMPTION: `Transport.open()` maps every
  pyusb `USBError` to a `TransportError` (`transport.py` `open()` and `_map_usb_error()`),
  so a replug still retries. `usb.core.NoBackendError` (no libusb DLL) now stops: it is
  permanent.
* A `SettingsError` from `apply()` in `open_device()` now also stops with no retry. That is
  correct: the same settings fail every time.
* The worker's `_handle()` (errors after open) does not change.
* Stage 140 adds the `generator` limits to `volts-cal.json`. A value out of limit is a
  `CalibrationFileError` too; the same no-retry path covers it.
* I-03: run the suite with `usb.core.find` patched to return `None` (a scratch wrapper that
  patches it and calls `pytest.main(["-q"])`), as in stage 135. I-01:
  `git grep -i -E "HTHardDll|HTSoftDll|Hantek6000B.*\.sys"` in `hantek6254\` gives no code
  match.
* Measurements: write the verification row in the `measurements/` shard that the index
  names for this stage range (stage 138 split). ASSUMPTION: the shard exists.
* Use the Write tool for any scratch Python script and run it with `python -I` (C-01).

## Optional fixes

* None.

## Open questions

* Should a damaged file give a Retry button in the window instead of a restart? Stage 170
  owns the GUI error text; write the user's answer there.
