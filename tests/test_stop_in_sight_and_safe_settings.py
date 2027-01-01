# =============================================================================
# URTC Tester - STOP ALL stays in sight, a confirmed frame is what repeats, and settings are not lost
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import tester_config

ROOT = Path(__file__).resolve().parents[1]

try:
    import qt_tester
    from PySide6.QtCore import QCoreApplication
except ImportError:  # PySide6 is not installed
    qt_tester = None

PROBE = r"""
import os, sys, time
sys.path.insert(0, sys.argv[1])
from PySide6.QtCore import QObject, QUrl, Qt, Signal
from PySide6.QtGui import QGuiApplication, QWindow
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle
from PySide6.QtTest import QTest
import qt_tester


class Bus:
    def send_frame(self, can_id, data=b""):
        pass

    def read_frame(self, timeout=0.0):
        return None

    def close(self):
        pass


QQuickStyle.setStyle("Basic")
app = QGuiApplication([])
bridge = qt_tester.TesterQtBridge()
stops = []
original = bridge._send_all_off
bridge._send_all_off = lambda: stops.append(1)
bridge._transport = bridge._attach_node_picker(Bus())
bridge._listen_only = False
engine = QQmlApplicationEngine()
engine.rootContext().setContextProperty("testerBackend", bridge)
engine.load(QUrl.fromLocalFile(os.path.join(sys.argv[1], "assets", "qml", "TesterDeck.qml")))
window = engine.rootObjects()[0]
window.setVisibility(QWindow.Visibility.Windowed)
window.setWidth(1080)
window.setHeight(680)


def pump(seconds=0.5):
    end = time.time() + seconds
    while time.time() < end:
        app.processEvents()
        time.sleep(0.01)


window.requestActivate()
bridge.changed.emit()
pump(1.0)
button = window.findChild(QObject, "headerStopAll")
corner = button.mapToScene(button.boundingRect().topLeft())
far = button.mapToScene(button.boundingRect().bottomRight())
assert button.isVisible() and corner.x() >= 0 and corner.y() >= 0 and far.x() <= window.width() and far.y() <= window.height(), (corner, far)
QTest.keyClick(window, Qt.Key.Key_F12)
pump()
assert len(stops) == 1, "F12 did not stop"
dialogs = [d for d in window.findChildren(QObject) if "Dialog" in d.metaObject().className() and d.property("modal") is True]
assert dialogs, "no modal question found"
dialogs[0].setProperty("visible", True)
pump()
QTest.keyClick(window, Qt.Key.Key_F12)
pump()
assert len(stops) == 2, "F12 did not stop with a question open"
dialogs[0].setProperty("visible", False)

# what is read from the board ticks the boxes; nothing can be written before
write = window.findChild(QObject, "featuresWriteButton")
assert write.property("enabled") is False
bridge._on_query_result("features", {"stored": 0x21, "running": 0x21, "supported": 0xFF})
pump()
assert write.property("enabled") is True
assert bridge.featuresChange(0x23, 0) == "+HEALTH_PROFILE", bridge.featuresChange(0x23, 0)
assert window.property("seenFeatures") == "33,0"
print("OK")
sys.stdout.flush()
os._exit(0)
"""


class Recorder:
    def __init__(self):
        self.sent = []
        self.fail = False

    def send_frame(self, can_id, data=b""):
        if self.fail:
            raise OSError("the adapter is gone")
        self.sent.append((can_id, bytes(data)))

    def read_frame(self, timeout=0.0):
        return None

    def close(self):
        pass


@unittest.skipIf(qt_tester is None, "PySide6 is not available")
class TheWindowTests(unittest.TestCase):
    def test_stop_all_is_on_screen_and_f12_works_with_a_question_open(self):
        env = dict(os.environ, QT_QPA_PLATFORM="offscreen", PYTHONDONTWRITEBYTECODE="1")
        if sys.platform == "win32":
            env.setdefault("QT_QPA_FONTDIR", os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "Fonts"))
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            result = subprocess.run([sys.executable, "-c", PROBE, str(ROOT)], cwd=folder, env=env, capture_output=True, text=True, timeout=120)
        self.assertEqual((result.returncode, result.stdout.strip()), (0, "OK"), result.stderr[-2000:])


@unittest.skipIf(qt_tester is None, "PySide6 is not available")
class TheBridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._app = QCoreApplication.instance() or QCoreApplication([])

    def setUp(self):
        self.bridge = qt_tester.TesterQtBridge()
        self.lines = []
        self.bridge._log = self.lines.append
        self.bus = Recorder()
        self.bridge._transport = self.bridge._attach_node_picker(self.bus)
        self.bridge._listen_only = False

    def test_the_confirmed_frame_repeats_whatever_is_typed_afterwards(self):
        self.bridge.setCustomFramePeriodic(True, "200", "AA", "50")
        self.bridge.sendCustomFramePeriodicTick()
        self.assertEqual(self.bus.sent[-1], (0x200, b"\xaa"))

    def test_a_failed_send_ends_the_repetition_and_is_said(self):
        self.bridge.setCustomFramePeriodic(True, "200", "AA", "50")
        self.bus.fail = True
        self.bridge.sendCustomFramePeriodicTick()
        self.assertFalse(self.bridge.customFramePeriodicActive)
        self.bridge.sendCustomFrame("200", "AA")
        self.assertEqual(sum("custom_frame" in line for line in self.lines), 2)

    def test_the_functions_are_not_written_before_they_are_read(self):
        self.bridge.writeFeatures(0x01)
        self.assertEqual(self.bus.sent, [])
        self.assertTrue(any(line.startswith("FEATURES_BLOCKED") for line in self.lines))

    def test_disconnecting_forgets_what_the_board_said(self):
        self.bridge._on_query_result("features", {"stored": 0x21, "running": 0x21, "supported": 0xFF})
        self.assertTrue(self.bridge.featuresRead)
        self.bridge.toggleConnection()
        self.assertFalse(self.bridge.featuresRead)
        self.assertEqual(self.bridge.featuresText, "")

    def test_the_thermal_view_asks_which_sensor_is_fitted(self):
        seen = []

        def read(send, receive, variant="90640"):
            seen.append(variant)
            return [[20.0] * 16 for _ in range(12)]

        with mock.patch.object(self.bridge, "_read_one", return_value=b"\x02"), mock.patch.object(qt_tester.extras, "read_thermal_image", read):
            with mock.patch.object(type(self.bridge), "canUseUtilityPanels", new=True):
                self.bridge.readThermalImage()
                end = time.time() + 5
                while not seen and time.time() < end:
                    time.sleep(0.02)
        self.assertEqual(seen, ["90641"])


class SettingsAndPackageTests(unittest.TestCase):
    def test_a_damaged_settings_file_is_kept_and_not_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "config.json"
            path.write_text('{"trusted_keys": {"a": "b"},}', encoding="utf-8")
            with mock.patch.object(tester_config, "CONFIG_PATH", str(path)):
                self.assertTrue(tester_config.config_damaged())
                self.assertEqual(tester_config.load_config(), {})
                self.assertFalse(tester_config.save_config({"language": "spanish"}))
            self.assertEqual(path.read_text(encoding="utf-8"), '{"trusted_keys": {"a": "b"},}')
            self.assertEqual(Path(str(path) + ".damaged").read_bytes(), path.read_bytes())

    def test_a_missing_file_is_not_damaged(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(tester_config, "CONFIG_PATH", str(Path(folder) / "config.json")):
            self.assertFalse(tester_config.config_damaged())
            self.assertTrue(tester_config.save_config({"language": "spanish"}))
            self.assertEqual(json.loads((Path(folder) / "config.json").read_text(encoding="utf-8")), {"language": "spanish"})

    def test_the_build_scripts_keep_the_rest_of_dist_and_ship_the_plans(self):
        bat = (ROOT / "build_exe.bat").read_text(encoding="utf-8")
        sh = (ROOT / "build_exe.sh").read_text(encoding="utf-8")
        self.assertNotIn("rmdir /s /q dist\n", bat.replace("\r\n", "\n"))
        self.assertNotIn("rm -rf build dist\n", sh.replace("\r\n", "\n"))
        self.assertIn(r"dist\plans", bat)
        self.assertIn("dist/plans", sh)
        self.assertIn("firmware language plans", (ROOT / ".github" / "workflows" / "exe-build.yml").read_text(encoding="utf-8"))

    @unittest.skipIf(qt_tester is None, "PySide6 is not available")
    def test_the_plans_next_to_the_program_are_listed_with_those_of_the_person(self):
        with tempfile.TemporaryDirectory() as data, mock.patch.object(tester_config, "data_dir", data), mock.patch.object(sys, "frozen", True, create=True):
            bridge = qt_tester.TesterQtBridge()
            bridge.refreshPlans()
            self.assertTrue(bridge._plan_list, "no plan found next to the program")


if __name__ == "__main__":
    unittest.main()
