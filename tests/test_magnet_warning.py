# =============================================================================
# URTC Tester - a warning before anything that would release an electromagnet that holds something
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
import unittest
from pathlib import Path
from unittest import mock

import advanced_protocol as protocol

try:
    import qt_tester
    from PySide6.QtCore import QCoreApplication
except ImportError:  # PySide6 is not installed
    qt_tester = None
    QCoreApplication = None

DECK = Path(__file__).resolve().parent.parent / "assets" / "qml" / "TesterDeck.qml"


class Recorder:
    def __init__(self):
        self.sent = []

    def send_frame(self, can_id, data=b""):
        self.sent.append((can_id, bytes(data)))

    def read_frame(self, timeout=0.0):
        return None

    def close(self):
        pass


@unittest.skipIf(qt_tester is None, "PySide6 is not available")
class MagnetHoldingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._app = QCoreApplication.instance() or QCoreApplication([])

    def setUp(self):
        patcher = mock.patch.object(qt_tester, "save_config", return_value=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.bridge = qt_tester.TesterQtBridge()
        self.bridge._log = lambda text: None
        self.bus = Recorder()
        self.bridge._transport = self.bridge._attach_node_picker(self.bus)
        self.bridge._listen_only = False

    def test_the_magnet_is_holding_from_the_order_to_hold_until_the_order_to_let_go(self):
        self.assertFalse(self.bridge.magnetHolding)
        self.bridge._transport.send_frame(*protocol.magnet_frame(True))
        self.assertTrue(self.bridge.magnetHolding)
        self.bridge.setElectromagnet(False)
        self.assertFalse(self.bridge.magnetHolding)

    def test_stop_all_and_disconnecting_let_it_go(self):
        for leave in (self.bridge.stopAllOutputs, self.bridge.toggleConnection):
            self.bridge._transport.send_frame(*protocol.magnet_frame(True))
            leave()
            self.assertFalse(self.bridge.magnetHolding)


class MagnetWarningInTheWindowTests(unittest.TestCase):
    def test_disconnecting_changing_profile_and_closing_ask_first_and_stop_all_does_not(self):
        deck = DECK.read_text(encoding="utf-8")
        for needle in ("window.guardMagnet(function() { testerBackend.toggleConnection() })",
                       "window.guardMagnet(function() { testerBackend.selectToolProfile(toolId) })",
                       "onClosing: function(close)", "TITLE_MAGNET_HOLDING", "MSG_MAGNET_HOLDING", "magnetStopAll"):
            self.assertIn(needle, deck)
        self.assertIn("onClicked: testerBackend.stopAllOutputs()", deck)


if __name__ == "__main__":
    unittest.main()
