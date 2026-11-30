r"""guilive: drive the main window offscreen with the real scope (stages 080, 090).

Run from the workspace root, with the compensation output (0 to 2 V, 1 kHz) on CH1:
    uv run --project hantek6254 python .llm\instruments\guilive\guilive.py [--replug] [--events]

Steps (each prints PASS or FAIL):
1. Open MainWindow(device_factory=scope_factory()): the scope with the user files of the
   application (zero trim, gain match, volts correction; stage 135). Wait for the device.
2. Single at the defaults (1 V/div, 0.5 ms/div, rising, 1 V, Auto): CH1 low 0 div, high 2 div,
   triggered. Save window-default.png.
3. CH1 0.5 V/div: CH1 high 4 div.
4. 0.2 ms/div: frequency of CH1 from the rising edges is 1000 Hz +-2 %. Save window-02ms.png.
5. Falling edge: CH1 is high before time 0 and low after time 0.
6. Normal mode, level 2.5 V (above the signal), 1 V/div: Run for 1.5 s, no frame. Stop.
7. Auto mode, Run for 3 s: frames per second (PASS at 20 or more).
8. Measurements at the defaults: CH1 Vpp COMP_VPP (2.08 V) +-0.1 V, frequency 1000 Hz +-2 %.
9. Depth 16384, 4 channels (one 65536-byte read): 16384 points, triggered, CH1 low before
   time 0 and high after it, Vpp and frequency in limits. Run frame rate (recorded only).
10. Depth 65536, CH1 only: the same checks.
11. Horizontal position +5 div (4 channels, 4096): the rate is about half (CLOCK / 306), the
    record covers the screen, the edge is at time 0.
12. Save a record, load it: the same raw bytes. Open it in the window: "Replay", the same
    measurements. Export CSV: 4097 lines.
13. Only with --replug: Run, then the user disconnects the scope. Wait 600 s for "No device". The user
   connects the scope again. Wait 600 s for the device. Single gives a frame.
Exit code 0 = all PASS.
"""

import argparse
import os
import pathlib
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QPA_FONTDIR", "C:/Windows/Fonts")

import numpy as np  # noqa: E402
import pyqtgraph as pg  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402

from hantek6254.analysis import Record, measure  # noqa: E402
from hantek6254.gui.app import scope_factory  # noqa: E402
from hantek6254.device.timing import CLOCK  # noqa: E402
from hantek6254.device.timing import RANGES  # noqa: E402
from hantek6254.gui.controls import TIMEBASES  # noqa: E402
from hantek6254.gui.window import MainWindow  # noqa: E402

COMP_VPP = 2.08
# Vpp of the compensation output. Stage 135: with the volts correction (FNIRSI meter scale)
# the high level is 2.07 V and Vpp 2.11 V; without it, Vpp 2.04 V. Not exactly 2.000 V.

results = []


def wait(condition, timeout):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        QApplication.processEvents()
        if condition():
            return True
        time.sleep(0.002)
    return False


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}", flush=True)


def single(window, settle=0.3):
    wait(lambda: False, settle)   # let the worker apply the new settings
    count = window.frame_count
    window.single_button.click()
    ok = wait(lambda: window.frame_count == count + 1 and window.state == "Stopped", 5)
    x, y = window.curves[0].getOriginalDataset()
    return ok, np.asarray(x), np.asarray(y)


def ch1(window):
    wave = window.capture.wave
    return measure(wave.volts[0], wave.rate)


def edge_at_zero(x, y):
    before = y[(x > -100e-6) & (x < -5e-6)].mean()
    after = y[(x > 5e-6) & (x < 100e-6)].mean()
    return before, after


def levels(y):
    return float(np.percentile(y, 5)), float(np.percentile(y, 95))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--replug", action="store_true")
    parser.add_argument("--events", action="store_true", help="print every worker signal")
    parser.add_argument("--out", default=".llm/scratch/guilive")
    args = parser.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    pg.setConfigOptions(antialias=True)
    window = MainWindow(device_factory=scope_factory(), device_name="USB")
    window.resize(1400, 760)
    window.show()
    c = window.controls
    if args.events:
        t_events = time.monotonic()

        def event(name):
            return lambda *a: print(f"  {time.monotonic() - t_events:7.2f} s  {name} "
                                    f"{a[0] if a and isinstance(a[0], (str, float)) else ''}",
                                    flush=True)
        for name in ("opened", "closed", "configured", "state_changed", "failed"):
            getattr(window.worker, name).connect(event(name))

    t0 = time.monotonic()
    ok = wait(lambda: window.device_ready or window.state_label.text() == "No device", 10)
    check("1 open", ok and window.device_ready,
          f"{time.monotonic() - t0:.2f} s, rate {window.rate_label.text()} "
          f"{window.message_label.text()}")
    if not window.device_ready:
        window.close()
        return 1

    single(window)   # the first frame after open can hold a transient (stage 050)
    ok, x, y = single(window)
    low, high = levels(y)
    check("2 default single", ok and abs(low) < 0.15 and abs(high - 2) < 0.15
          and window.trigger_label.text() == "Triggered",
          f"low {low:+.2f} div, high {high:+.2f} div, {window.trigger_label.text()}, "
          f"x {x[0] * 1e3:.3f} to {x[-1] * 1e3:.3f} ms")
    window.grab().save(str(out / "window-default.png"))

    c.range_boxes[0].setCurrentIndex(RANGES.index(0.5))
    ok, x, y = single(window)
    low, high = levels(y)
    check("3 CH1 0.5 V/div", ok and abs(low) < 0.25 and abs(high - 4) < 0.25,
          f"low {low:+.2f} div, high {high:+.2f} div")

    c.timebase_box.setCurrentIndex(TIMEBASES.index(0.2e-3))
    ok, x, y = single(window)
    rising = np.flatnonzero((y[:-1] < 2) & (y[1:] >= 2))
    freq = (len(rising) - 1) / (x[rising[-1]] - x[rising[0]]) if len(rising) > 1 else 0.0
    check("4 0.2 ms/div", ok and abs(freq - 1000) < 20,
          f"rate {window.rate_label.text()}, {len(rising)} edges, {freq:.1f} Hz")
    window.grab().save(str(out / "window-02ms.png"))

    c.edge_box.setCurrentIndex(1)
    ok, x, y = single(window)
    before = y[(x > -50e-6) & (x < -5e-6)].mean()
    after = y[(x > 5e-6) & (x < 50e-6)].mean()
    check("5 falling edge", ok and before > 3 and after < 1 and window.trigger.falling,
          f"before {before:+.2f} div, after {after:+.2f} div, {window.trigger_label.text()}")

    c.range_boxes[0].setCurrentIndex(RANGES.index(1.0))
    c.edge_box.setCurrentIndex(0)
    c.mode_box.setCurrentIndex(1)
    c.level_box.setValue(2.5)
    wait(lambda: False, 0.3)
    count = window.frame_count
    window.run_button.click()
    wait(lambda: False, 1.5)
    running = window.state == "Running"
    window.stop_button.click()
    stopped = wait(lambda: window.state == "Stopped", 3)
    check("6 normal mode, level above signal", running and stopped
          and window.frame_count == count,
          f"frames {window.frame_count - count}, message '{window.message_label.text()}'")

    c.mode_box.setCurrentIndex(0)
    c.level_box.setValue(1.0)
    c.timebase_box.setCurrentIndex(TIMEBASES.index(0.5e-3))
    wait(lambda: False, 0.3)
    window.run_button.click()
    wait(lambda: window.frame_count > count + 1, 3)
    start, t1 = window.frame_count, time.monotonic()
    wait(lambda: False, 3.0)
    fps = (window.frame_count - start) / (time.monotonic() - t1)
    window.stop_button.click()
    wait(lambda: window.state == "Stopped", 3)
    check("7 run frame rate", fps >= 20,
          f"{fps:.1f} frames/s, status '{window.fps_label.text()}', "
          f"message '{window.message_label.text()}'")

    c.mode_box.setCurrentIndex(0)
    ok, x, y = single(window)
    m = ch1(window)
    check("8 measurements", ok and abs(m.peak_to_peak - COMP_VPP) < 0.1
          and m.frequency and abs(m.frequency - 1000) < 20,
          f"Vpp {m.peak_to_peak:.3f} V, mean {m.mean:.3f} V, RMS {m.rms:.3f} V, "
          f"freq {m.frequency or 0:.1f} Hz, table '{window.table.item(0, 5).text()}'")

    c.depth_box.setCurrentIndex(2)
    ok, x, y = single(window, 0.5)
    m = ch1(window)
    before, after = edge_at_zero(x, y)
    check("9 depth 16384, 4 ch", ok and len(x) == 16384 and window.trigger_label.text() ==
          "Triggered" and before < 0.5 and after > 1.5 and abs(m.peak_to_peak - COMP_VPP) < 0.1
          and m.frequency and abs(m.frequency - 1000) < 20,
          f"{len(x)} points, rate {window.rate_label.text()}, index "
          f"{window.capture.record.trigger_index}, before {before:+.2f}, after {after:+.2f} "
          f"div, Vpp {m.peak_to_peak:.3f} V, {m.frequency or 0:.1f} Hz")
    window.grab().save(str(out / "window-16384.png"))
    count = window.frame_count
    window.run_button.click()
    wait(lambda: window.frame_count > count + 1, 3)
    start, t1 = window.frame_count, time.monotonic()
    wait(lambda: False, 2.0)
    fps16 = (window.frame_count - start) / (time.monotonic() - t1)
    window.stop_button.click()
    wait(lambda: window.state == "Stopped", 3)
    print(f"INFO  depth 16384 run: {fps16:.1f} frames/s, message "
          f"'{window.message_label.text()}'", flush=True)

    for ch in (1, 2, 3):
        c.channel_boxes[ch].setChecked(False)
    c.depth_box.setCurrentIndex(c.depth_box.count() - 1)
    ok, x, y = single(window, 0.5)
    m = ch1(window)
    before, after = edge_at_zero(x, y)
    check("10 depth 65536, CH1", ok and len(x) == 65536 and window.trigger_label.text() ==
          "Triggered" and before < 0.5 and after > 1.5 and abs(m.peak_to_peak - COMP_VPP) < 0.1
          and m.frequency and abs(m.frequency - 1000) < 20,
          f"{len(x)} points, rate {window.rate_label.text()}, index "
          f"{window.capture.record.trigger_index}, before {before:+.2f}, after {after:+.2f} "
          f"div, Vpp {m.peak_to_peak:.3f} V, {m.frequency or 0:.1f} Hz")

    for ch in (1, 2, 3):
        c.channel_boxes[ch].setChecked(True)
    c.depth_box.setCurrentIndex(0)
    c.position_box.setValue(5.0)
    ok, x, y = single(window, 0.5)
    before, after = edge_at_zero(x, y)
    check("11 position +5 div", ok and window.settings.rate == CLOCK / 306
          and x[-1] >= 4.9e-3 and before < 0.5 and after > 1.5,
          f"rate {window.rate_label.text()}, x {x[0] * 1e3:.3f} to {x[-1] * 1e3:.3f} ms, "
          f"before {before:+.2f}, after {after:+.2f} div")
    window.grab().save(str(out / "window-position.png"))
    c.position_box.setValue(0.0)

    ok, x, y = single(window)
    m = ch1(window)
    saved = window.capture.record
    window.save_record(out / "capture.hk6254")
    loaded = Record.load(out / "capture.hk6254")
    window.export_csv(out / "capture.csv")
    lines = len((out / "capture.csv").read_text().splitlines())
    opened = window.open_record(out / "capture.hk6254")
    m2 = ch1(window)
    check("12 save, load, replay, CSV", ok and loaded == saved and opened
          and window.state_label.text() == "Replay: capture.hk6254"
          and m2.peak_to_peak == m.peak_to_peak and lines == 4097,
          f"{(out / 'capture.hk6254').stat().st_size} bytes, CSV {lines} lines, "
          f"state '{window.state_label.text()}'")
    window.grab().save(str(out / "window-replay.png"))

    if args.replug:
        window.run_button.click()   # a disconnect is found by the next USB transfer
        wait(lambda: window.state == "Running", 3)
        print(f"ACTION: disconnect the scope USB cable now. State {window.state}", flush=True)
        lost = wait(lambda: window.state_label.text() == "No device", 600)
        check("13a disconnect gives No device", lost, window.message_label.text())
        print("ACTION: connect the scope USB cable again now.", flush=True)
        back = wait(lambda: window.device_ready, 600)
        check("13b reconnect", back, window.rate_label.text())
        if back:
            ok, x, y = single(window)
            ok2, x, y = single(window)
            low, high = levels(y)
            check("13c single after reconnect", ok and ok2 and abs(high - 2) < 0.15,
                  f"low {low:+.2f} div, high {high:+.2f} div")

    window.close()
    print("PASS" if all(results) else "FAIL")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
