# hantek6254 — decisions

**Role:** what we chose and why. Append only. Number in tens.
**Cap:** 40 KB.
**Updated:** 2026-12-04 (stage 250)

## 10. Do not use the Hantek kernel driver

* **Date:** 2026-11-28
* **Decision:** Use the Microsoft WinUSB driver and libusb. Do not install or load the Hantek
  driver.
* **Why:** Memory Integrity blocks `Hantek6000BAMD64.SYS` (Code Integrity event 3111, failure
  bitmap 0x2). All three vendor copies of the x64 driver have a section alignment of 0x80 and a
  writable and executable `INIT` section. HVCI does not accept this layout. A change to the file
  breaks the Microsoft signature. Hantek publishes no compatible driver. The newest vendor
  driver is dated 2025-11-25. WinUSB is a Microsoft inbox driver and HVCI accepts it.
* **Rejected options:** Disable Memory Integrity (the user refused, because it lowers kernel
  protection). Windows 10 virtual machine with USB pass-through (it keeps the vendor software,
  but it adds a second operating system). Linux Mint (it works with libusb, but the user wants
  Windows).
* **Affects:** specifications.md §11 Non-goals, invariants I-01 and I-02, stage 030.

## 20. Python with PyQt6 and pyqtgraph for the GUI

* **Date:** 2026-11-28
* **Decision:** Write the application in Python 3.12. Use PyQt6 for the window and pyqtgraph for
  the waveform plot.
* **Why:** The upstream protocol code is Python (pyusb). PyQt6 is already installed on the PC.
  pyqtgraph draws 4 live channels at a high refresh rate. The user chose this option.
* **Rejected options:** Tkinter with matplotlib (matplotlib redraws are too slow for a live
  display). A C or C++ application on libhantek6xx4 (no C compiler is installed, and the work is
  larger).
* **Affects:** specifications.md §20, stages 060 and 070.

## 30. Base the protocol on libhantek6xx4 and hantek6254bd-mac

* **Date:** 2026-11-28
* **Decision:** Port the USB protocol from hantek6254bd-mac (MIT, Python). Use libhantek6xx4
  (BSD-2-Clause, C) as the second reference. Keep both license notices in the product
  `THIRD_PARTY_NOTICES.md`.
* **Why:** hantek6254bd-mac is the only code known to operate a 6254BD. It needs no vendor DLL
  and no firmware upload. Its transport uses only pyusb, so it can run on Windows.
* **Rejected options:** Reverse engineering of the Hantek DLLs (more work, unclear legal state).
  Calls into `HTHardDll.dll` (it needs the Hantek driver).
* **Affects:** stages 020, 040, 050. Invariant I-05.

## 40. uv manages the product environment

* **Date:** 2026-11-28
* **Decision:** Use uv and a `pyproject.toml` in the product repository. The virtual
  environment lives in `hantek6254\.venv` and is not committed.
* **Why:** uv is installed. It gives a repeatable environment that does not touch the global
  Python packages.
* **Rejected options:** Global pip install (it mixes with other projects on the PC).
* **Affects:** specifications.md §20, stage 010.

## 50. MIT license for the product

* **Date:** 2026-11-28
* **Decision:** License the product under MIT. `LICENSE` holds the text. The copyright holder is
  Freudenthal.
* **Why:** The user asked for the most open license, "like MIT". The upstream code is MIT and
  BSD-2-Clause. Both licenses require that copies keep their notices. Thus a public-domain
  license (Unlicense, CC0, 0BSD) does not make the adapted code more open. MIT is the most open
  license that agrees with the upstream terms in a simple way.
* **Rejected options:** Unlicense, CC0, 0BSD (the upstream notice terms still apply to the
  adapted code). GPL (less open).
* **Affects:** `LICENSE`, `THIRD_PARTY_NOTICES.md`, `pyproject.toml`, known gap G-04.

## 60. Trigger index from the end address and a measured delay

* **Date:** 2026-11-28
* **Decision:** `trigger_index()` uses the end address minus the post-trigger window (cmd
  `0x10` `after`), the phase byte, and a delay of 27 ticks (rising) or 28 ticks (falling) of the
  125 MHz clock. The index is the first sample at or after the edge (`ceil`). With 2 lanes at
  250 MSa/s, the offset in the group comes from phase bit 0 and bit 3 of end − trigger address.
* **Why:** The trigger address of hantek6254bd-mac is one sample group early or late in some
  captures (stage 090: errors up to 8 samples). Measured on 1600 captures: the end address is
  stable, and the delay does not change with the level or the rate. Result: within 1 sample at
  1.56–250 MSa/s in all lane modes.
* **Rejected options:** A search for the level crossing in the source data near the hardware
  index. On a slow edge, ADC rounding moves the first sample at the level code by half a code,
  1–5 samples at 250 MSa/s to 1 GSa/s. The hardware formula is better.
* **Affects:** `device/scope.py`, `systems/device.md`, known gap G-03.

## 70. Amplitude table as a ratio to the 4-input value

* **Date:** 2026-11-28
* **Decision:** Read the amplitude table (EEPROM `0x1B00`) and send cmd `0x1E` stream gains =
  1024 × word(ADC inputs) / word(4 ADC inputs). With 4 ADC inputs (up to 250 MSa/s) the gain
  stays 1024. The offset words add half a code so the zero stays at 128 after the FPGA
  truncates.
* **Why:** The table belongs to each scope. Applied as the vendor DLL does (the word itself),
  every mode read 2.5–5.4 % high against the compensation output, also at low rates where the
  gain was correct (stage 100: 2.000 V at 1 V/div). The vendor full-scale values for our board
  are the same as ours, so this is not a register difference. As a ratio, the table brings
  500 MSa/s and 1 GSa/s from −1 % and −7.7 % to between −0.2 % and +2.6 % of the 25 MSa/s
  value, and leaves the verified gain at ≤ 250 MSa/s unchanged.
* **Rejected options:** The word itself (vendor). Gain 1024 everywhere (stage 100, −7.7 %).
  Factors measured on this unit only (not valid for other units). A gain match from a user
  signal (needs the probe on the compensation output; backlog 106).
* **Affects:** `device/calibration.py`, `device/scope.py`, known gap G-06.
* Note (stage 220, 2026-12-03): the Why takes "2.000 V at 1 V/div" (stage 100) as the
  correct gain. That premise was wrong: against the FNIRSI meter the scope read 1.5–5.8 %
  low (stage 130), and the compensation output is about 2.08 V (stage 135). The decision
  stays: the table is a ratio between ADC input modes, and the volts correction (§160)
  sets the absolute scale.

## 80. Zero trim with the offset DAC, measured by the user

* **Date:** 2026-11-28
* **Decision:** `hantek6254 --zero-cal` measures, with all inputs open, the DAC steps that put
  the open input at code 128 for each channel, range, and clock multiplier (1, 2, 4, 8). It
  saves them in `%LOCALAPPDATA%\hantek6254\zero-trim.json` with the device string. `Scope`
  adds them to the calibration midpoint. A file of another scope is not used.
* **Why:** The factory table has one zero for each block of ranges. The error is an input
  offset (2.2–2.9 mV) that grows with the gain, and it changes with the ADC clock (CH3 at
  20 mV/div: +1.6 codes at 1–125 MSa/s, +0.5 at 250 MSa/s). It cannot come from the EEPROM.
  The DAC keeps the full ADC range, which a software subtraction does not (36 codes at
  2 mV/div). The search measures the step on the scope; the pair span predicts it within
  0.77–0.84.
* **Rejected options:** Software offset in the decode (loses ADC range, and records would
  hold uncorrected codes). An EEPROM write (not allowed; the table is the factory data). A
  trim by ADC input count only (misses the 250 MSa/s change).
* **Affects:** `device/calibration.py`, `device/scope.py`, `gui/app.py`, known gap G-05.

## 90. Gain match with the full scale and fine gain registers

* **Date:** 2026-11-28
* **Decision:** `hantek6254 --gain-cal` measures, with the probe compensation output on one or
  more inputs, for 1 and 2 ADC inputs: the HMCAD1511 full scale code (`0x55`) of each channel
  and range group that gives the 25 MSa/s amplitude, and a fine gain code (`0x34`–`0x37`) for
  each of the 8 branches. It saves them in `%LOCALAPPDATA%\hantek6254\gain-match.json`.
  With two channels at 500 MSa/s the shared `0x55` is the mean of their codes. cmd `0x1E` stays
  ×1, except for a rest of 0.8 % or more (code limit, or two channels with codes far apart).
  The branch codes are shared by all channels: a new run uses the mean of the old and new
  codes. A channel without a match keeps the table ratio (§70).
* **Why:** Both registers act before the 8-bit codes and change the gain smoothly (measured).
  cmd `0x1E` acts on the codes and truncates: a stream factor of 0.1–0.5 % changes no code, so
  the first design (stream factors in cmd `0x1E`) could not converge. Measured results: the
  amplitude at 500 MSa/s and 1 GSa/s is within 0.3 % of 25 MSa/s (was −7.7 % without and
  +2.6 % with the table ratio), and the core spread is 0.1–0.4 code (was 1.4–1.8).
* **Rejected options:** Stream factors in cmd `0x1E` (truncation). A gain per range group in
  cmd `0x1E` (same problem; and the groups differ by ≤ 1 full scale code). Branch codes per
  channel (more data and configurations; the shared codes leave ≤ 0.6 code).
* **Affects:** `device/calibration.py`, `device/scope.py`, `gui/app.py`, known gap G-06.

## 100. 4-input gain match, ADC power-down route, unused channel in lane 4

* **Date:** 2026-11-28
* **Decision:** (1) `--gain-cal` also measures, for 4 ADC inputs, fine gain codes [even, odd]
  for each signal channel on each ADC input it can use, against the same channel alone at
  25 MSa/s (input 1 even branch = reference, code 0). The application writes the codes of the
  channel on each input; an input with no code for that channel uses the mean of the other
  channels on it. (2) The route powers the ADC down around `0x31` (libhantek6xx4), then
  writes `0x33`, `0x55`, the input select, and the fine gains. (3) With 3 channels the fourth
  lane samples the channel that is not enabled. (4) A new run replaces the 1- and 2-input
  branch codes (no mean of runs). File version 3.
* **Why:** Measured: inputs 2–4 read +0.2 to +0.9 % above input 1, and the input error changes
  by up to 0.3 % with the channel, so the codes are per channel and input. Without the
  power-down, each 2-input route starts in one of two states (branch errors ×1 or ×1.2): the
  spread of stage 106 moved between 0.2 and 0.6 code from one setup to the next, and the
  mean of runs mixed the states. The repeat of the last channel on input 4 made CH3 read 1 %
  high. Result: −0.17 to +0.06 % on all input positions of CH3, CH4; spreads ≤ 0.21 code.
* **Rejected options:** One code pair per input for all channels (0.3 % channel spread at
  1 V/div). Per-channel branch codes for 1 and 2 ADC inputs (the codes of CH3 and CH4 differ
  by ≤ 8 steps once the route state is fixed). Codes per coarse gain (the mean of 0.5 and
  1 V/div leaves ≤ 0.17 %).
* **Affects:** `device/calibration.py`, `device/scope.py`, known gap G-09 (closed), G-10.

## 110. Launcher: GUI entry point and shortcut, no frozen executable

* **Date:** 2026-11-28
* **Decision:** A GUI entry point `hantek6254-gui` (uv makes a windowless `.exe` in `.venv`)
  and `hantek6254 --install-shortcut`, which makes a desktop and Start menu shortcut to it
  with an icon that Qt draws and writes as `.ico`. Start errors go to a log file and a
  message box.
* **Why:** It needs no new package and no download, it starts the same code as
  `uv run hantek6254`, and `uv sync` keeps it current (the project is installed editable).
  Tested on this PC: the shortcut starts the window with no console, and the user confirmed
  the icon and a live trace.
* **Rejected options:** PyInstaller or another frozen executable (a new download, a large
  output, and antivirus false positives are common; it must be built again after each
  change). Shortcut to `uvw run` (a sync at each start, slower). An installer (MSIX, Inno
  Setup: extra tools).
* **Affects:** `pyproject.toml`, `gui/app.py`, `gui/launcher.py`, README.

## 120. Zoom and scroll of the time axis, view only

* **Date:** 2026-11-28
* **Decision:** Depth keeps setting the sample rate (time/div fixes the 10-division window).
  The plot gets x zoom and scroll with the pyqtgraph `ViewBox` defaults (wheel, left drag,
  right drag = x zoom), limited to the record and the window, at least 20 samples. Reset by
  double-click, "Reset zoom", a time/div or position change, and replay. Zoomed ticks are at
  1, 2, 5 × 10^n steps. A time cursor pair moves into the view only when both lines are out.
* **Why:** The user asked for zoom and scroll and chose it over a depth that sets the time
  span (that would not agree with time/div). At the maximum rate, a large depth gives a
  record longer than the screen (1 GSa/s, 65536 points: 65.5 µs against 500 ns); before, only
  the window could be seen. The old cursor rule (move when one line leaves) would move the
  pair at each zoom on one line. Ticks at the window divisions would need up to 7 digits when
  zoomed far from 0. User check on the scope: all OK. Run frame rate unchanged (28.3/s).
* **Rejected options:** Depth sets the time span (fixed rate). Right drag off (needs a
  `ViewBox` subclass; x zoom is harmless). Measurements of the visible part only (later, if
  needed).
* **Affects:** `gui/view.py`, `gui/window.py`, `gui/cursors.py`, README.

## 130. Generator control from the vendor DLL code, as the DLL does

* **Date:** 2026-11-28
* **Decision:** `Scope.set_generator(GeneratorSettings)` sends the commands of the SDK path
  (`ddsSetCmd(0)`, `ddsSetFAOC`, the 4096-point wave download, `ddsSetOnOff`) with the DLL
  formulas, the DLL frequency scale (199.902 MHz), and the factory amplitude scale from
  EEPROM `0x15E0`. Waves: sine, ramp, square, DC. Limits 25 MHz and ±3.5 V. It sends only
  what changed. `open()` sends no generator command.
* **Why:** No open-source code controls the generator. The DLL code gives every byte, and
  the first output test worked with them. A trim from our own loopback would trust the scope
  gain (±1.5 %, no outside reference), and the frequency error (+245 ppm) is measured against
  the scope clock only. The output keeps its state between sessions, so `open()` must not
  change it without the user (the GUI stage decides).
* **Rejected options:** Our own amplitude and frequency trims (no outside reference; possible
  later with a multimeter). Noise waves, burst, sweep, AM/FM, arbitrary waves (not needed
  now; §60 records the commands). Switching the output off in `open()`.
* **Affects:** `device/generator.py`, `device/scope.py`, `acquisition/`, README, G-12.

## 140. Generator panel: one row, the window state wins, off at close

* **Date:** 2026-11-29
* **Decision:** The generator controls are one row under the measurement table. Amplitude is
  in Vpp. Frequency is SI text with 1-2-5 steps. The amplitude and offset ranges limit each
  other. The worker sends the panel settings at each open (start and reconnect) and switches
  the output off at shut-down.
* **Why:** A group in the side panel fell below the 760 px window (it needed a scroll bar
  and hid the Output state). Vpp is what generators and the measurement table show. The
  output keeps its state between sessions (§130), so without a send at open the panel could
  show "off" while the output is on. An output left on after the window closes can drive a
  circuit that the user no longer watches.
* **Rejected options:** A side panel group in a scroll area (first try in this stage). Read
  the output state from the scope (no command known). Keep the output on at close (the
  Python API still does this).
* **Affects:** `gui/generator_panel.py`, `gui/worker.py`, `gui/window.py`, README.

## 150. The FNIRSI meter is the DC reference; the Hantek is the transfer between passes

* **Date:** 2026-11-29
* **Decision:** DC volts of the FNIRSI 2C53T meter are the voltage reference of the bench.
  Results are "against the 2C53T meter, ±0.5 %". The FNIRSI modes are exclusive, so a check
  reads the meter (meter mode) and the FNIRSI channels (scope mode) in two passes at the
  same generator levels. The Hantek channels read both passes; their mean shift is the
  correction from one pass to the other, and the source check (CH1–CH4 mean within
  max(1 mV, 0.25 code)). Meter levels stay within −1.8 to +2.6 V, where the FNIRSI in
  meter mode does not load the node.
* **Why:** The meter has 0.1 mV steps and 0.05 mV noise; both scopes are 8-bit, and the
  errors to settle are 2–7 %. In meter mode the FNIRSI scope inputs load the node beyond
  −2 V and +2.8 V (stage 130, `load`), so the node is not the same in the two passes there.
  A per-channel limit of 0.2 code failed on Hantek zero drift (G-08) and on code steps, not
  on the source.
* **Rejected options:** The Hantek or the FNIRSI channels as the reference (8-bit, gains
  not verified). FNIRSI AC volts (±1 %, bandwidth not given). Levels to ±3.4 V (loaded).
* **Affects:** `.llm/instruments/crosscheck/`, backlog 135.

## 160. Volts correction: a per-unit factor for each channel and range, applied in the decode

* **Date:** 2026-11-29
* **Decision:** `%LOCALAPPDATA%\hantek6254\volts-cal.json` holds a factor (true volts /
  nominal volts) for each channel and range, with the device string. `Scope` loads it (GUI:
  `scope_factory()`), puts the factors of the frame ranges in `Frame.gains`, and moves the
  trigger code so that the trigger is at the corrected volts. `decode()` and `Record`
  multiply by it; a record file has the key `gains` only when a factor is not 1. The
  instrument `crosscheck export` makes the file from measurements against the FNIRSI meter
  (mean of stage 130 `dc` and the healthy `gaincheck` runs). No file: the nominal scale.
* **Why:** The scope reads 1.5–15 % low (G-13, G-15), differently for each channel and
  range, also with the gain match (which matches modes of one channel to each other, not to
  volts). The gain match keeps 1, 2, and 4 ADC inputs within 0.3 %, so one factor for each
  channel and range is enough (run 4: 1, 2, 4 channels within ±0.5 %). A factor in the
  decode keeps the raw codes and the ADC range. The trigger level stays a nominal code in
  the GUI, so the GUI did not change.
* **Rejected options:** Change `CODES_PER_DIV` (one value for all). A factor per ADC input
  count (not needed, run 4). The full-scale register (`0x55`) for the absolute gain (it is
  shared between channels, and the gain match uses it). Factors in the product source (they
  belong to one unit). Store corrected V/div in the record `scales` (they must be the
  range values).
* **Affects:** `device/calibration.py`, `device/scope.py`, `acquisition/decode.py`,
  `analysis/records.py`, `gui/app.py`, `.llm/instruments/crosscheck/gain.py`, G-13, G-15.

## 170. Generator trim: per-unit values in the volts correction file, applied in the device layer

* **Date:** 2026-12-03
* **Decision:** `volts-cal.json` has an optional key `generator` (`GeneratorTrim`: offset
  gain, offset zero in V, amplitude gain, frequency gain; each true / set; version stays 1).
  `Scope.set_generator()` sends the parameters for (offset − zero) / offset gain, amplitude /
  amplitude gain, frequency / frequency gain; `Scope.generator` and the GUI keep the set
  values. With a trim the amplitude word is clamped at 2048, not the millivolts at 3500. No
  trim: the bytes of the DLL. `crosscheck export` writes the trim: offset from the stage 130
  sweep fit, frequency from `clock.csv`, amplitude gain = the mean of the meter (0.05 Hz) and
  the Hantek (100 Hz) means of `amp.csv`.
* **Why:** The output was 3–7 % from the set value (G-12) on this unit. The amplitude at
  0.05 Hz is about 1.5 % below that at 100 Hz; the mean keeps both within about ±1.3 %
  (`gentrim`). The trim belongs to one unit, like the volts factors, so it is in the same file.
* **Rejected options:** An EEPROM write (`dsoSetDDSCali`): never. A trim in the GUI (the
  device layer serves all callers). The meter value alone for the amplitude (100 Hz read up to
  +2.2 %). A second file (one per-unit file is enough).
* **Affects:** `device/calibration.py`, `device/scope.py`, `device/generator.py`,
  `.llm/instruments/crosscheck/gain.py`, G-12.

## 180. Window state: one JSON file next to the calibration files, output off at start

* **Date:** 2026-12-03
* **Decision:** The window of the real scope saves its setup at close in
  `%LOCALAPPDATA%\hantek6254\window-state.json` and loads it at start (`gui/state.py`,
  `MainWindow(state_path=...)`). Keys: `version` (1), `enabled`, `ranges`, `coupling`,
  `probes`, `offsets`, `position`, `timebase`, `depth`, `source`, `falling`, `level` (volts at
  the probe tip), `auto`, `generator` (wave, frequency, amplitude, offset, duty; `enabled`
  always false), `cursor_mode`, `folder`, `geometry` (base64 of `saveGeometry()`). The
  generator output is off at each start: saved as false and forced to false at load (§140).
  `load()` checks every value; one bad value or a damaged file gives all the defaults, a
  WARNING in the log and the message in the status bar, never an exception. The save is
  atomic. `--simulated`, the instruments and the tests make the window with no state path: no
  file is read or written.
* **Why:** Every start used the defaults: a user with ×10 probes read volts 10 times low until
  they set the probe again. The file is per user and per PC, like the calibration files.
* **Rejected options:** QSettings or the registry (a second place for user data, hard to
  delete by hand). A state for `--simulated` (it would change the instrument and test
  windows). Loading the good keys of a damaged file (a mix of saved and default values that
  the user did not set). Saving the output state (§140: the output is off at start).
* **Affects:** `gui/state.py`, `gui/window.py`, `gui/controls.py`, `gui/app.py`.

## 190. Clip flag from the limit codes of the cmd 0x1E gains

* **Date:** 2026-12-04
* **Decision:** The FPGA gives floor((code × gain + offset) / 1024) for each stream and clamps
  the result to 0–255 (measured, stage 250). `poll()` puts a (low, high) pair for each
  channel in `Frame.clip_codes`, from the gains that were sent last (`limit_codes()`,
  `clip_codes()` in `device/calibration.py`). A channel in two or more streams gets the
  highest low and the lowest high. `decode()` and `Record.waveform()` flag a channel that
  has a code at or past its pair. At a gain of 1024 or more the pair is (0, 255): no change.
  A record keeps the pairs; the file has the key `clip_codes` only when a pair is not
  (0, 255). `SimulatedScope` frames have (0, 255).
* **Why:** `clipcheck` on this unit (CH1, CH2 on Gen Out, DC ±3.0 V at 0.5 V/div): at the
  table gains of this unit (1034–1107) a saturated input gave exactly 0 and 255 at 1 GSa/s
  and 500 MSa/s: a clamp (a wrap would give 247 and 8 at gain 1107). With a forced gain of
  1000 it gave 3 and 252, with 960 it gave 8 and 247, at 1 GSa/s and at 25 MSa/s: the
  predicted values. The old test (code 0 or 255) did not flag them. A table ratio or a
  gain match factor below 1 (another unit, another range) would hide a clipped signal (G-19).
* **Rejected options:** A fixed margin from 0 and 255 (it flags valid codes at gain 1024 and
  misses a gain below about 0.97). Clamp the codes in software (it changes the saved codes).
  Calculate the pairs again from the record settings (a record does not keep the stream
  gains or the gain match).
* **Affects:** `device/calibration.py`, `device/scope.py`, `acquisition/decode.py`,
  `analysis/records.py`; G-19 closed.
