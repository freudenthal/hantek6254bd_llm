r"""guishot: render the main window offscreen and measure the frame rate (stage 070).

Run from the workspace root (no scope needed):
    uv run --project hantek6254 python .llm\instruments\guishot\guishot.py [out.png]

1. Open MainWindow with the simulated device, offscreen, 1400 x 760.
2. Single: wait for one frame. Save the window to a PNG (default
   .llm\scratch\guishot\window.png). Look at it: 4 traces, legend, buttons, status bar.
3. Run for 2 s. Print the frame count and frames per second. Stop and close.

Exit code 0 = PASS (a frame came, and Run gave 20 to 31 frames per second), 1 = FAIL.
"""

import os
import pathlib
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
# The offscreen platform finds no fonts by itself on Windows.
os.environ.setdefault("QT_QPA_FONTDIR", "C:/Windows/Fonts")

import pyqtgraph as pg  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402

from hantek6254.gui.window import MainWindow  # noqa: E402


def wait(condition, timeout):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        QApplication.processEvents()
        if condition():
            return True
        time.sleep(0.002)
    return False


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".llm/scratch/guishot/window.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    pg.setConfigOptions(antialias=True)
    window = MainWindow()
    window.resize(1400, 760)
    window.show()
    ok = wait(lambda: window.device_ready, 5)
    window.single_button.click()
    ok &= wait(lambda: window.frame_count == 1 and window.state == "Stopped", 5)
    wait(lambda: False, 0.2)
    window.grab().save(str(out))
    print(f"Single: {window.frame_count} frame. Saved {out}")
    start = window.frame_count
    window.run_button.click()
    t0 = time.monotonic()
    wait(lambda: False, 2.0)
    dt = time.monotonic() - t0
    window.stop_button.click()
    wait(lambda: window.state == "Stopped", 2)
    fps = (window.frame_count - start) / dt
    print(f"Run: {window.frame_count - start} frames in {dt:.2f} s = {fps:.1f} frames/s, "
          f"status '{window.fps_label.text()}'")
    ok &= 20 <= fps <= 31
    window.close()
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
