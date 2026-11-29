r"""guilive: drive the main window offscreen with the real scope (stage 080).

Run from the workspace root, with the compensation output (0 to 2 V, 1 kHz) on CH1:
    uv run --project hantek6254 python .llm\instruments\guilive\guilive.py [--replug] [--events]

Steps (each prints PASS or FAIL):
1. Open MainWindow(device_factory=Scope). Wait for the device.
2. Single at the defaults (1 V/div, 0.5 ms/div, rising, 1 V, Auto): CH1 low 0 div, high 2 div,
   triggered. Save window-default.png.
3. CH1 0.5 V/div: CH1 high 4 div.
4. 0.2 ms/div: frequency of CH1 from the rising edges is 1000 Hz +-2 %. Save window-02ms.png.
5. Falling edge: CH1 is high before time 0 and low after time 0.
6. Normal mode, level 2.5 V (above the signal), 1 V/div: Run for 1.5 s, no frame. Stop.
7. Auto mode, Run for 3 s: frames per second (PASS at 20 or more).
8. Only with --replug: Run, then the user disconnects the scope. Wait 600 s for "No device". The user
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

from hantek6254.device import Scope  # noqa: E402
from hantek6254.device.timing import RANGES  # noqa: E402
from hantek6254.gui.controls import TIMEBASES  # noqa: E402
from hantek6254.gui.window import MainWindow  # noqa: E402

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
    x, y = window.curves[0].getData()
    return ok, np.asarray(x), np.asarray(y)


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
    window = MainWindow(device_factory=Scope, device_name="USB")
    window.resize(1300, 700)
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

    if args.replug:
        window.run_button.click()   # a disconnect is found by the next USB transfer
        wait(lambda: window.state == "Running", 3)
        print(f"ACTION: disconnect the scope USB cable now. State {window.state}", flush=True)
        lost = wait(lambda: window.state_label.text() == "No device", 600)
        check("8a disconnect gives No device", lost, window.message_label.text())
        print("ACTION: connect the scope USB cable again now.", flush=True)
        back = wait(lambda: window.device_ready, 600)
        check("8b reconnect", back, window.rate_label.text())
        if back:
            ok, x, y = single(window)
            ok2, x, y = single(window)
            low, high = levels(y)
            check("8c single after reconnect", ok and ok2 and abs(high - 2) < 0.15,
                  f"low {low:+.2f} div, high {high:+.2f} div")

    window.close()
    print("PASS" if all(results) else "FAIL")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
