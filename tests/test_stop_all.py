# =============================================================================
# URTC Tester - stopping: nothing switches an output on again after STOP ALL, and switching off is never blocked
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
import threading
import unittest
from unittest import mock

import advanced_protocol as protocol

try:
    import qt_tester
    from PySide6.QtCore import QCoreApplication
except ImportError:  # PySide6 is not installed
    qt_tester = None
    QCoreApplication = None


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
class StopAllTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._app = QCoreApplication.instance() or QCoreApplication([])

    def setUp(self):
        patcher = mock.patch.object(qt_tester, "save_config", return_value=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.bridge = qt_tester.TesterQtBridge()
        self.logs = []
        self.bridge._log = self.logs.append
        self.bus = Recorder()
        self.bridge._transport = self.bus
        self.bridge._listen_only = False

    def test_a_cancelled_plan_can_only_send_offs(self):
        cancelled = threading.Event()
        plan = qt_tester._StoppablePlanTransport(self.bus, cancelled, threading.RLock())
        heat = (qt_tester.CAN_ID_SOLDER_SETPOINT, b"\x00\xa0")
        plan.send_frame(*heat)
        cancelled.set()
        plan.send_frame(*heat)
        for frame in protocol.all_off_frames():
            plan.send_frame(*frame)
        self.assertEqual(self.bus.sent, [heat, *protocol.all_off_frames()])

    def test_stop_all_cancels_the_plan_and_the_repeated_hand_written_frame(self):
        self.bridge._plan_running = True
        self.bridge._custom_periodic_active = True
        self.bridge.stopAllOutputs()
        self.assertTrue(self.bridge._plan_cancel.is_set())
        self.assertFalse(self.bridge._custom_periodic_active)
        self.assertEqual(self.bus.sent, protocol.all_off_frames())
        self.assertEqual(self.bridge.stopWarning, "")

    def _refusing_bus(self, refusing_passes):
        """A serial adapter that says it did not transmit the first ``refusing_passes`` passes of the offs."""
        bus = self.bus
        bus.refusals = 0
        passes = []

        def refused_since(count, wait=0.06):
            passes.append(1)
            if len(passes) <= refusing_passes:
                bus.refusals += 1
            return bus.refusals > count

        bus.refused_since = refused_since
        return passes

    def test_stop_all_sends_the_offs_again_when_the_adapter_refused_them(self):
        self._refusing_bus(1)
        self.bridge.stopAllOutputs()
        self.assertEqual(self.bus.sent, protocol.all_off_frames() * 2)
        self.assertEqual(self.bridge.stopWarning, "")

    def test_stop_all_refused_every_time_is_not_taken_as_done(self):
        passes = self._refusing_bus(99)
        self.bridge.stopAllOutputs()
        self.assertEqual(len(passes), 3)
        self.assertNotEqual(self.bridge.stopWarning, "")

    def test_the_panel_forgets_what_was_stopped_and_a_moved_control_sends_nothing(self):
        panel = self.bridge.toolPanel
        panel._active.add((0, 0))
        panel._confirmed[(0, 0)] = {"x": 230.0}
        panel._latched[(13, 0, 0)] = True
        self.bridge.stopAllOutputs()
        self.assertEqual(panel._active, set())
        self.assertEqual(panel._confirmed, {})
        self.assertEqual(panel._latched, {})

    def test_with_several_heads_stop_all_reaches_every_one_without_a_selection(self):
        class Blocked(Recorder):
            picker = mock.Mock(mode="multi")

            def send_frame(self, can_id, data=b""):
                if can_id != qt_tester.wire.encode_mn_safe_stop(0)[0]:
                    raise RuntimeError("no head selected")
                super().send_frame(can_id, data)

        self.bridge._transport = Blocked()
        self.bridge.stopAllOutputs()
        self.assertEqual(self.bridge._transport.sent, [qt_tester.wire.encode_mn_safe_stop(qt_tester.STOP_REASON_HOST_LAPSE)])
        self.assertEqual(self.bridge.stopWarning, "")

    def test_a_stop_that_did_not_get_out_is_said(self):
        self.bus.send_frame = mock.Mock(side_effect=OSError("unplugged"))
        self.bridge.stopAllOutputs()
        self.assertNotEqual(self.bridge.stopWarning, "")

    def test_one_output_can_be_switched_off_while_the_program_is_busy(self):
        self.bridge._busy = True
        self.bridge._watchdog_stops["solder"] = threading.Event()
        self.bridge.setWatchdogOutput("solder", False, "", "")
        self.assertNotIn("solder", self.bridge._watchdog_stops)
        self.assertEqual(self.bus.sent, [(qt_tester.CAN_ID_SOLDER_SETPOINT, b"\x00\x00")])
        self.bus.sent.clear()
        self.bridge.setElectromagnet(False)
        self.assertEqual(self.bus.sent, [protocol.magnet_frame(False)])

    def test_disconnecting_switches_everything_off_before_the_port_closes(self):
        self.bridge.toggleConnection()
        self.assertTrue(set(protocol.all_off_frames()) <= set(self.bus.sent))

    def test_changing_the_tool_switches_everything_off(self):
        other = next(tool for tool in qt_tester.TOOL_NAMES if tool != self.bridge._selected_tool_id)
        self.bridge.selectToolProfile(other)
        self.assertEqual(self.bus.sent, protocol.all_off_frames())


if __name__ == "__main__":
    unittest.main()
