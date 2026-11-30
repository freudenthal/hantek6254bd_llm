# FNIRSI 2C53T with OpenScope firmware — use from this workspace

**Source:** the FNIRSI workspace `C:\Users\greenblob\Documents\fnirsi\` (another workspace with
its own `.llm` and its own agent):
* `References/FNIRSI-2C53T-hardware-report.md` §2, §8, §9, §10 (hardware and specifications).
* `OpenScope-2C53T/tools/openscope_host/` (Python host library `openscope` 0.8.0, `README.md`,
  `openscope/device.py`, `openscope/proto.py`).
* `OpenScope-2C53T/docs/design/remote_protocol.md` (the USB protocol).
* `.llm/projects/OpenScope-2C53T/corrections.md` (C-100, C-110, C-120, C-170, C-210).
**Read:** 2026-11-29, from the code and the documents. **Status:** used from this workspace
in stage 130 (`.llm/instruments/crosscheck/`). Values marked ASSUMPTION are not checked.

## 10. What the unit is

A handheld 2-channel scope, a multimeter, and a signal generator. The unit runs the
OpenScope guest firmware (not the stock FNIRSI firmware). The firmware gives a USB serial
port (CDC) with a binary protocol and an ASCII shell.

| Block | Part | Facts for this workspace |
|---|---|---|
| Scope | 2 × 8-bit ADC, 125 MS/s per channel | Raw counts only. Gain measured on one bench unit, no per-unit gain, no zero point. |
| Multimeter | SDIC SD7502, 24-bit, 20,000 counts | Galvanically isolated from USB, the BNC shells, and the generator. COM to USB ground > 40 MΩ. |
| Generator | MCU 12-bit DAC, 100 samples per period | 1 Hz–50 kHz, 0.1–3.0 V, unipolar, about 50 Ω. |
| USB | AT32 virtual COM port, `2E3C:5740` | **Never rebind this device with Zadig or WinUSB.** The Hantek bind is `04B5:6CDE` only. |

Meter specification (manufacturer):

| Function | Ranges | Accuracy |
|---|---|---|
| DC voltage | 1.9999 / 19.999 / 199.99 / 1000 V | ±(0.5 % + 3 counts) |
| AC voltage | 1.9999 / 19.999 / 199.99 / 750.0 V | ±(1 % + 3 counts); bandwidth not given |

Seen: one review found the meter about 2× better than its specification. The FNIRSI project
read 3.253–3.255 V on a 3.3 V rail for 10 minutes (2,290 readings). No outside reference has
checked this unit's meter. Use it as a precise reference with a 0.5 % accuracy limit.

## 20. Python access

The host library needs only `pyserial`. It is not installed in the `hantek6254` environment.
Two ways (stage 130 chooses one):
* No download: append to `sys.path` the folder
  `fnirsi\OpenScope-2C53T\tools\openscope_host` and the FNIRSI venv folder
  `fnirsi\venvs\openscope\Lib\site-packages` (it has `pyserial` 3.5). Append, do not
  insert, so that the `hantek6254` packages come first. Seen in stage 130: `serial` imports
  from there (both environments are Python 3.12).
* With a download (ask the user first): `uv run --with pyserial ...`.

```python
from openscope.device import Device, Nak

dev = Device.open()          # finds 2E3C:5740; port=None. Raises NoDevice if not found.
try:
    print(dev.status(), dev.scope_state())
finally:
    dev.close()
```

| Method | Use | Mode needed |
|---|---|---|
| `status()` | Firmware, protocol, mode, battery, flags | any |
| `description()` | Rates per timebase code, volts/div per range (at the BNC), probe, meter functions, generator waveforms. Cached per connection | any |
| `scope_state()` | Mode, timebase, V/div and tier per channel, trigger, running, probe | any |
| `set_mode(name)` | `"scope"`, `"meter"`, `"siggen"`, `"settings"`. The unit presses MENU up to 5 times (up to 5 s) | any |
| `meter()` | One `MeterReading` | meter |
| `set_meter_function("dc-voltage")` | Like the Function key. Takes 1.4 s (up to 4.5 s); `NOT_READY` meanwhile | meter |
| `waveform(mask)` | One capture, `Waveform` per channel (mask 1 = CH1, 2 = CH2, 3 = both) | scope |
| `set_vdiv(ch, range_idx)`, `set_timebase(code)`, `set_trigger(mode, edge, source, level)`, `run_stop(bool)` | Scope settings. `set_vdiv` channel is 1 or 2 (0 gives `ValueError`, stage 130) | scope |
| `set_probe(ch, 1 or 10)` | The probe menu setting | any |
| `siggen()`, `set_siggen(...)` | Generator state and set | siggen for set |

Errors: `Nak` (with `.code`: `NOT_READY`, `UNSUPPORTED_IN_MODE`, `NO_CAPTURE_DATA`,
`NO_NEW_DATA`, `BAD_ARG`), `Timeout`, `DeviceError`. The CLI gives the same calls:
`python -m openscope state | describe | meter --count N | scope --frames N --channels 1,2`.

## 30. Modes are exclusive

The unit has one mode at a time (0 scope, 1 meter, 2 signal generator, 3 settings).
`meter()` works only in meter mode. `waveform()` works only in scope mode. Outside the mode
the unit answers `UNSUPPORTED_IN_MODE`. Thus a script cannot read the meter and the scope
channels at the same time. Read them in two passes with the same source levels, and check
that the source is the same in both passes with a third instrument (for example the Hantek
channels).

The mode changes the load on the scope inputs. In meter mode the FNIRSI CH1/CH2 inputs load
the node below about −2.0 V and above about +2.8 V (stage 130: a generator at −3.4 V set
read −3.17 V with the unit in meter mode, −3.60 V in scope mode). Keep levels that the meter
reads within −1.8 to +2.6 V when the FNIRSI channels are on the same node.

## 40. Meter readings

`MeterReading`: `update_count` (goes up with each new reading, about 4 per second),
`value` (float), `unit`, `display` (the text on the LCD, for example "OL"), `result`
(`normal`, `overrange`, `overload`, ...), flags `negative`, `ac`, `autorange`, `hold`, and
`submode` (the function id in force).
* Before the first reading, and for 1.4–4.5 s after a function change, `meter()` raises
  `Nak NOT_READY`. A reading whose `submode` is the requested function id is from that
  function.
* Use only readings with `result == "normal"` and a new `update_count`.
* `value` has the sign (stage 130: 17 negative levels, `display` "-0.1762" → −0.17621,
  `negative` set). The noise is 0.00–0.05 mV below 2 V; drift ≤ 0.2 mV in 10 minutes.
* Near a range change (about ±2 V) single readings can be far off (standard deviation of
  20 readings up to 28 mV, stage 130). Use the median, or drop such levels.
* The meter selects its range itself (autorange). There is no host range command: 0.1 mV
  steps up to 1.9999 V, 1 mV steps up to 19.999 V.
* Input resistance: not given. ASSUMPTION: about 10 MΩ (usual for this class).

## 50. Scope readings

`Waveform`: `frame_id`, `channel` (0 or 1), `samples` (raw unsigned counts, bytes),
`vdiv_idx`, `timebase_idx`, `sample_rate_hz` (0 = not trusted), `uv_per_div` and
`counts_per_div` (gain of bench unit #1, 0 = none), `head_skip` (do not use samples before
this index), flags (`calibrated` is always 0 today).
* Counts give amplitudes only. Volts need a gain and a zero point per range; neither is
  measured for this unit. A DC reference gives both (counts per volt and the count at 0 V).
* `volts_per_count` and `uv_per_div` include the probe setting (C-100). Set or check the
  probe ×1 (`scope_state().probe`) before a volts claim.
* `frame_id` changes with each new capture. Two reads with the same id are the same record.
  `waveform(mask, newer_than=id)` raises `Nak NO_NEW_DATA` when no new record exists.
* In trigger Single the unit reports `running` while it holds its record (C-120). Use Auto
  for DC levels.
* AC or DC coupling has no host command. The user sets it on the unit. With AC coupling a
  DC level reads as the zero count; a check must find this and stop.
* Clipping: counts at 0 or 255, but range 0 stops at 227 (stage 130). Treat ≥ 226 as
  clipped, and drop fit points with a large residual.
* With a DC level the trigger does not fire and Auto makes the records (about 4 per
  second). Poll `waveform()` at 0.2 s or slower: with 30 ms polls no new record came for
  10 s (stage 130; cause not known).
* While a channel is at count 0 (clipped low) the unit makes no new record, also in Auto
  with Run (stage 130: 1 frame id in 6 s; 12 records in 3 s again when the level came back
  on the screen). A check must use a short timeout and treat "no record" as clipped.
* The zero count is far from 128 and is different per channel and range (stage 130: range 0
  CH1 84, CH2 140). Measure it; do not assume mid scale.

## 60. Signal generator

`set_siggen(waveform, freq_hz, amp_v, duty_pct, output_on)` in generator mode. The firmware
rounds to 1 Hz and 0.1 V. An output that the host switches on goes off about 3 s after the
host stops talking to the unit (host lease): poll `siggen()` to keep it on.

## 70. Rules for an agent of this workspace

* The FNIRSI workspace belongs to another project. Read its files. Write nothing there.
* Do not install firmware or touch the flash: no `update`, `fwload`, `fwapply`, `backup`,
  IAP drive, or DFU. Do not send ASCII shell lines (`shell`).
* One program at a time on the port. Before a run, ask the user that no FNIRSI session, GUI,
  or `openscope` command uses the unit.
* Before a run, record `status()`, `scope_state()`, the meter function, and the generator
  state. At the end, put the same settings back. A host setting is saved in the unit at the
  next key press, MENU, or power-off countdown.
* A frozen LCD with a live USB link is not a crash. The watchdog resets the unit about 9 s
  after a stall (C-110, C-170). After a reset, read `status()` and tell the user.
* Record the cabling that the user gives. The FNIRSI project records its own unit state in
  its `todo.md`; a change of cabling for this workspace makes that record wrong, so tell the
  user.
