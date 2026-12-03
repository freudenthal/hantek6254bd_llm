r"""genpanel: the generator panel of the main window on the real scope (stages 125, 200).

Gen Out must be on CH1 (BNC cable or probe at x1). Run from the workspace root:
    uv run --project hantek6254 python -I -B .llm\instruments\genpanel\genpanel.py

Every scope here is the scope of the application (`scope_factory()`, C-03): the generator trim
and the volts correction of the user files.

Steps (each prints PASS or FAIL):
1. A scope switches the output on (sine 1 kHz, 1 V) and closes, as an earlier session.
2. MainWindow(device_factory=scope_factory()), offscreen. The panel default (output off) goes
   to the scope at open: CH1 is flat.
3. Panel sine 1 kHz, 2 Vpp, output on: CH1 frequency within 0.1 %, Vpp (from RMS) within
   SINE_VPP (stage 200: the trim and the volts correction).
4. Square 10 kHz, duty 25 %, 50 us/div: frequency within 0.1 %, high part 0.25 +- 0.02.
5. DC, level 1 V: CH1 mean 1 V within DC_MEAN (stage 200) and flat.
6. Sine 1 kHz, Run, frequency up one step (2 kHz) during Run: frames continue, no error.
   Single: 2 kHz. The window image goes to `.llm/scratch/genpanel/window-generator.png`
   (a failed save is a FAIL).
7. Close the window: a new scope reads a flat CH1 (the output is off).
Exit code 0 = all PASS.
"""

import math
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QPA_FONTDIR", "C:/Windows/Fonts")

from PyQt6.QtWidgets import QApplication  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gencheck"))
from gencheck import capture_ch1, levels  # noqa: E402

from hantek6254.acquisition.decode import CODES_PER_DIV  # noqa: E402
from hantek6254.analysis import measure  # noqa: E402
from hantek6254.device import GeneratorSettings  # noqa: E402
from hantek6254.gui.app import scope_factory  # noqa: E402
from hantek6254.gui.controls import TIMEBASES  # noqa: E402
from hantek6254.gui.window import MainWindow  # noqa: E402

OUT_DIR = Path(__file__).resolve().parents[2] / "scratch" / "genpanel"

# Limits in percent, stage 200: 2 x the worst error of two runs on scope_factory(), rounded
# up to 0.5 %, not tighter than 1.5 % (worst: sine Vpp +1.45 %, DC mean -0.74 %). Stage 125
# (bare Scope, G-12): sine Vpp -10 to +2, DC mean -2 to +5.
SINE_VPP = (-3.0, 3.0)
DC_MEAN = (-1.5, 1.5)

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
    """Two Single captures (the first can hold the change); measure CH1 of the second."""
    for _ in range(2):
        wait(lambda: False, settle)
        count = window.frame_count
        window.single_button.click()
        wait(lambda: window.frame_count == count + 1 and window.state == "Stopped", 5)
    wave = window.capture.wave
    volts = wave.volts[wave.channels.index(0)]
    scale = window.controls.scale(0)
    return volts, measure(volts, wave.rate, 2 * scale / CODES_PER_DIV, wave.clipped[0])


def set_wave(panel, wave):
    panel.wave_box.setCurrentIndex(panel.wave_box.findData(wave))


def main():
    # 1. An earlier session leaves the output on.
    with scope_factory()() as scope:
        scope.set_generator(GeneratorSettings("sine", 1000.0, 1.0, 0.0, 0.5, True))
        volts, rate, m = capture_ch1(scope, 0.5e-3)
        check("1 output on before the window", m.peak_to_peak > 1.5,
              f"Vpp {m.peak_to_peak:.3f} V")

    app = QApplication.instance() or QApplication(sys.argv[:1])
    window = MainWindow(device_factory=scope_factory(), device_name="USB")
    window.resize(1400, 760)
    window.show()
    panel, c = window.generator, window.controls
    try:
        ok = wait(lambda: window.device_ready, 15)
        check("2 window opens the scope", ok)
        volts, m = single(window)
        check("2 panel default switches the output off", m.peak_to_peak < 0.15,
              f"Vpp {m.peak_to_peak:.3f} V, mean {m.mean:+.3f} V")

        # 3. Sine 1 kHz, 2 Vpp.
        panel.output_button.click()
        volts, m = single(window)
        vpp = 2 * math.sqrt(2) * m.rms
        err = (vpp / 2.0 - 1) * 100
        f = m.frequency or 0.0
        check("3 sine 1 kHz 2 Vpp", abs(f - 1000) < 1 and SINE_VPP[0] < err < SINE_VPP[1],
              f"f {f:.3f} Hz, Vpp (RMS) {vpp:.3f} V ({err:+.1f} %), mean {m.mean:+.3f} V")

        # 4. Square 10 kHz, duty 25 %.
        c.timebase_box.setCurrentIndex(TIMEBASES.index(50e-6))
        set_wave(panel, "square")
        panel.frequency_box.setValue(10e3)
        panel.duty_box.setValue(25.0)
        volts, m = single(window)
        low, high, part = levels(volts)
        f = m.frequency or 0.0
        check("4 square 10 kHz duty 25 %", abs(f - 10e3) < 10 and abs(part - 0.25) < 0.02,
              f"f {f:.2f} Hz, high part {part:.3f}, low {low:+.3f} V, high {high:+.3f} V")

        # 5. DC 1 V.
        c.timebase_box.setCurrentIndex(TIMEBASES.index(0.5e-3))
        set_wave(panel, "dc")
        panel.offset_box.setValue(1.0)
        volts, m = single(window)
        err = (m.mean - 1.0) * 100
        check("5 DC 1 V", DC_MEAN[0] < err < DC_MEAN[1] and m.peak_to_peak < 0.15,
              f"mean {m.mean:+.4f} V ({err:+.1f} %), Vpp {m.peak_to_peak:.3f} V")

        # 6. A change during Run.
        set_wave(panel, "sine")
        panel.offset_box.setValue(0.0)
        panel.frequency_box.setValue(1000.0)
        wait(lambda: False, 0.3)
        window.run_button.click()
        wait(lambda: window.frame_count > 0 and window.state == "Running", 3)
        wait(lambda: False, 1.0)
        start = window.frame_count
        panel.frequency_box.stepUp()
        t0 = time.monotonic()
        wait(lambda: False, 2.0)
        fps = (window.frame_count - start) / (time.monotonic() - t0)
        message = window.message_label.text()
        window.stop_button.click()
        wait(lambda: window.state == "Stopped", 3)
        volts, m = single(window)
        f = m.frequency or 0.0
        check("6 change during Run", fps > 15 and not message and abs(f - 2000) < 2,
              f"{fps:.1f} frames/s after the change, message {message!r}, f {f:.3f} Hz")
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        image = OUT_DIR / "window-generator.png"
        check("6 window image saved", window.grab().save(str(image)), str(image))
    finally:
        window.close()

    # 7. The output is off after the window closes.
    with scope_factory()() as scope:
        volts, rate, m = capture_ch1(scope, 0.5e-3)
        check("7 output off after close", m.peak_to_peak < 0.15,
              f"Vpp {m.peak_to_peak:.3f} V, mean {m.mean:+.3f} V")
    del app
    print(f"{sum(results)} of {len(results)} PASS")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
