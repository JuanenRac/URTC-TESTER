# =============================================================================
# URTC-TESTER - tests/test_edges_and_properties.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Edge cases, cuts and seeded properties of the plan reader, the plan runner, the trace reader and player, and the files a run leaves."""
from __future__ import annotations

import json
import math
import random

import pytest

import advanced_protocol as protocol
import tester_cli
import tester_plan as tp
import tester_replay as replay
import tester_simulator as simulator
from tester_result_record import load_record
from tester_simulator import SimulatedBoard

SEED = 20260101


# -- the files a run leaves ------------------------------------------------------------------------------------------
def _report(name: str, outcome: str = tp.PASS) -> tp.PlanReport:
    return tp.PlanReport(name=name, outcome=outcome, trace=[f"trace of {outcome}"])


def test_two_runs_in_the_same_second_keep_their_own_files(tmp_path, monkeypatch):
    real = tester_cli.time.strftime
    monkeypatch.setattr(tester_cli.time, "strftime", lambda form, *rest: "20260101_120000" if form == "%Y%m%d_%H%M%S" else real(form, *rest))
    runs = [tester_cli.write_report(_report("line", outcome), "line", "simulate:in-memory", tmp_path, sign=False)
            for outcome in (tp.FAIL, tp.PASS, tp.ERROR)]
    assert len({log for log, _ in runs}) == 3 and len({record for _, record in runs}) == 3
    for (_log, record_path), outcome in zip(runs, (tp.FAIL, tp.PASS, tp.ERROR)):
        record = load_record(record_path, tmp_path)   # the hash of its own log still matches
        assert record.outcome == outcome
    assert len(list(tmp_path.glob("urtc_evidence_*.json"))) == 3


@pytest.mark.parametrize("command", ["info", "selftest"])
def test_an_output_folder_that_cannot_be_written_is_not_a_failed_board(tmp_path, capsys, command):
    blocked = tmp_path / "taken"
    blocked.write_text("a file where the folder should be", encoding="utf-8")
    code = tester_cli.main([command, "--transport", "simulate", "--out", str(blocked)])
    said = capsys.readouterr().out
    assert code == tester_cli.EXIT_ERROR
    assert "cannot write the log and the result record" in said
    assert blocked.read_text(encoding="utf-8") == "a file where the folder should be"


# -- reading a plan --------------------------------------------------------------------------------------------------
_WORDS = ["format", "name", "steps", "do", "id", "data", "value", "ms", "text", "tool", "label", "actuation", "keepalive_ms", "within_ms",
          "length", "offset", "width", "min", "max", "min_version", "hardware_id", "send", "wait", "confirm", "expect_frame", "x", ""]


def _anything(rng: random.Random, depth: int = 0):
    kinds = 7 if depth < 3 else 5
    kind = rng.randrange(kinds)
    if kind == 0:
        return rng.choice([None, True, False])
    if kind == 1:
        return rng.choice([-1, 0, 1, 8, 200, 0x7FF, 0x800, 10**30, 1.5, -0.0])
    if kind == 2:
        return rng.choice(_WORDS)
    if kind == 3:
        return rng.choice(["0x130", "010", "0xFFFF", "00" * 9, "0.3", "zz", "a" * 201])
    if kind == 4:
        return rng.choice(sorted(tp.STEP_FIELDS))
    if kind == 5:
        return [_anything(rng, depth + 1) for _ in range(rng.randrange(4))]
    return {rng.choice(_WORDS): _anything(rng, depth + 1) for _ in range(rng.randrange(6))}


def test_the_plan_check_answers_with_text_whatever_it_is_given():
    rng = random.Random(SEED)
    for _ in range(3000):
        step = {"do": rng.choice(sorted(tp.STEP_FIELDS))}
        for field in rng.sample(_WORDS, rng.randrange(5)):
            if field != "do":
                step[field] = _anything(rng)
        for plan in (_anything(rng), {"format": 1, "name": "p", "steps": [step]}, {"format": 1, "name": _anything(rng), "steps": _anything(rng)}):
            problems = tp.validate_plan(plan)
            assert isinstance(problems, list) and all(isinstance(p, str) for p in problems), plan


def test_a_damaged_plan_file_is_a_plan_error_and_nothing_else(tmp_path):
    good = json.dumps({"format": 1, "name": "p", "steps": [{"do": "send", "id": "0x110", "data": ""}, {"do": "wait", "ms": 5}]}).encode()
    rng = random.Random(SEED)
    path = tmp_path / "plan.json"
    for _ in range(400):
        damaged = bytearray(good[: rng.randrange(len(good) + 1)] if rng.random() < 0.3 else good)
        for _ in range(rng.randrange(1, 4)):
            if damaged:
                damaged[rng.randrange(len(damaged))] = rng.randrange(256)
        path.write_bytes(bytes(damaged))
        try:
            plan = tp.load_plan(path)
        except tp.PlanError:
            continue
        assert tp.validate_plan(plan) == []


# -- a bus that goes away in the middle of a plan --------------------------------------------------------------------
class _Clock:
    def __init__(self) -> None:
        self.now = 100.0

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


class _CutBoard:
    """A simulated head whose link fails on one call (a send or a read) and works again afterwards."""

    def __init__(self, fail_at: int, clock: _Clock) -> None:
        self.board = SimulatedBoard(0, clock=clock)
        self.clock = clock
        self.fail_at = fail_at
        self.calls = 0
        self.sent: list[tuple[int, bytes]] = []

    def _cut(self) -> None:
        self.calls += 1
        if self.calls == self.fail_at:
            raise OSError("link lost")

    def send_frame(self, can_id: int, data: bytes = b"") -> None:
        self._cut()
        self.sent.append((can_id, bytes(data)))
        self.board.send_frame(can_id, data)

    def read_frame(self, timeout: float = 0.05):
        self.clock.now += 0.01
        self._cut()
        return self.board.read_frame(timeout)


HEATING_PLAN = {"format": 1, "name": "cut", "actuation": True, "steps": [
    {"do": "expect_tool", "tool": 0}, {"do": "send", "id": "0x130", "data": "00A0", "keepalive_ms": 100}, {"do": "wait", "ms": 300},
    {"do": "expect_frame", "id": "0x111", "within_ms": 50}, {"do": "wait", "ms": 100}]}


def test_a_link_lost_at_any_point_never_escapes_and_always_ends_with_everything_off():
    off = list(protocol.all_off_frames())
    for fail_at in range(1, 70):
        clock = _Clock()
        board = _CutBoard(fail_at, clock)
        report = tp.run_plan(HEATING_PLAN, board, allow_actuation=True, clock=clock, sleep=clock.sleep)
        assert len(report.steps) == len(HEATING_PLAN["steps"])
        assert report.outcome in (tp.PASS, tp.FAIL, tp.ERROR)
        if (0x130, b"\x00\xa0") in board.sent:
            missing = [frame for frame in off if (frame[0], bytes(frame[1])) not in board.sent]
            assert len(missing) <= 1, fail_at   # one only when the cut fell on an "off" frame itself
            assert missing == [] or "1 frames could not be sent" in report.notes[-1]
        ended = [step.outcome for step in report.steps]
        if tp.ERROR in ended:
            assert set(ended[ended.index(tp.ERROR) + 1:]) <= {tp.SKIPPED}


# -- recorded traces -------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("line", [
    "     1)         5.0  Rx        0111  " + "9" * 5000 + "  00",        # a length with thousands of digits
    "     1)  " + "9" * 400 + "  Rx        0111  1  00",                   # a time too large to be a number of milliseconds
    "  " + "9" * 400 + " 1  111  Rx   d 1 00",
])
def test_a_line_with_an_absurd_number_is_refused_and_the_rest_is_read(line):
    good = "     2)         6.0  Rx        0111  1  2A"
    parsed = replay.parse_trace(line + "\n" + good)
    assert [(e.can_id, e.data, e.time_ms) for e in parsed.entries] == [(0x111, b"\x2a", 0.0)]
    assert parsed.rejected == 1


def test_damaged_traces_are_read_as_far_as_they_go():
    rows = ["     1)         1.5  Rx        0111  2  01 02", "     2)         2.5  Tx        0110  0", "   0.004000 1  7F9             Rx   d 3 01 02 03",
            "; a comment", "", "   0.001 1  1A1  Rx   d 8 00 11 22 33 44 55 66 77"]
    rng = random.Random(SEED)
    for _ in range(1500):
        text = list("\n".join(rng.sample(rows, rng.randrange(1, len(rows) + 1))))
        for _ in range(rng.randrange(5)):
            if text:
                text[rng.randrange(len(text))] = rng.choice("0123456789ABCDEFx.:;) RTxd\n\t")
        joined = "".join(text)
        parsed = replay.parse_trace(joined)
        times = [e.time_ms for e in parsed.entries]
        assert times == sorted(times) and all(math.isfinite(t) and t >= 0 for t in times)
        assert all(len(e.data) <= 8 and 0 <= e.can_id <= replay.MAX_ID for e in parsed.entries)
        assert all(len(data) <= 8 for _offset, _can_id, data in simulator.parse_trace(joined))


def test_every_frame_is_played_once_and_in_order_however_the_clock_and_the_pauses_fall():
    rng = random.Random(SEED)
    for _ in range(300):
        time_ms = 0.0
        entries = []
        for index in range(rng.randrange(1, 30)):
            entries.append(replay.Entry(time_ms, index, b""))
            time_ms += rng.choice([0.0, 1.0, 50.0, 3000.0])
        player = replay.TracePlayer(entries, speed=rng.choice(replay.SPEEDS))
        now = 0.0
        player.start(now)
        played = []
        for _ in range(5000):
            if player.state == replay.FINISHED:
                break
            now += rng.choice([0.0, 7.0, 400.0, 5000.0])
            if rng.random() < 0.15:
                player.pause(now)
                now += 10000.0
                assert player.advance(now) == []
                player.start(now)
            played += player.advance(now)
        assert [e.can_id for e in played] == list(range(len(entries)))
        assert player.state == replay.FINISHED and player.progress == 1.0
        player.start(now)   # a finished trace starts again from the first frame
        assert player.advance(now)[0].can_id == 0


def test_a_looping_trace_never_floods_one_call_and_keeps_its_order():
    player = replay.TracePlayer([replay.Entry(0.0, 1, b""), replay.Entry(0.0, 2, b"")], loop=True)
    player.start(0.0)
    batch = player.advance(10_000_000.0)   # the window was stalled for hours
    assert len(batch) == replay.MAX_PER_ADVANCE
    assert [e.can_id for e in batch] == [1, 2] * (replay.MAX_PER_ADVANCE // 2)
    player.stop()
    assert player.advance(20_000_000.0) == [] and player.index == 0
