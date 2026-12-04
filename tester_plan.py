# =============================================================================
# URTC-TESTER - tester_plan.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Test plans: a short list of steps run against a tool head, with a result that can be checked afterwards.

A plan is a JSON file (``format`` 1): a ``name``, an optional ``description``, an optional ``actuation`` switch and a list
of ``steps``. Each step has a ``do`` and the fields that kind needs:

========== ==================================================================================================
expect_tool    ``tool``: the active tool answers 0x111 with this tool id
check_faults   the quick state (0x111) reports no system error, no CAN error, no thermal fault
query_version  0x7F8: the application answers; optional ``min_version`` (``"0.3.5"``) and ``hardware_id`` (``"0x0303CC01"``)
selftest       the at-rest communication check of the tool that answers (the one of the deck)
send           ``id`` and ``data`` (hex, up to 8 bytes); a read-only query is always allowed, any other frame needs the
               plan's ``"actuation": true`` and the operator's ``--allow-actuation``; the boot-loader, configuration and
               erase frames are never allowed. ``keepalive_ms`` (20 to 200) repeats a command while the plan waits: the
               firmware drops a heater, drill or laser order that is not refreshed within 250 ms
expect_frame   ``id``, ``within_ms`` (default 500); optional ``length`` and ``value`` (``offset``, ``width``, ``min``,
               ``max``: an unsigned big-endian field) of a frame that arrives after the last ``send``
wait           ``ms``: the frames keep being collected
confirm        ``text``: a person says that what they see is right
========== ==================================================================================================

Nothing here knows about a window or a command line: the runner gets a transport, an operator callback and a clock. After a
plan that sent anything beyond a query, every output is switched off again (the same "all off" frames as the deck).
"""
from __future__ import annotations

import json
import re
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import advanced_protocol as protocol
import tester_selftest
from tester_config import PLAN_DANGEROUS_IDS, TOOL_NAMES
from urtc_can import dangerous_ids as _dangerous
from urtc_can import protocol as wire
from urtc_can.quick_state import decode as decode_quick_state
from urtc_can.versioning import parse_version_answer

PLAN_FORMAT = 1
MAX_STEPS = 200
MAX_WAIT_MS = 60000
MIN_KEEPALIVE_MS, MAX_KEEPALIVE_MS = 20, 200  # the watchdog of a heater, a drill or a laser is 250 ms
DEFAULT_WITHIN_MS = 500
NAME_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
VERSION_PATTERN = re.compile(r"\d{1,5}\.\d{1,3}(\.\d{1,3})?")

PASS, FAIL, ERROR, SKIPPED, UNKNOWN = "pass", "fail", "error", "skipped", "unknown"

# Queries: the board answers and nothing changes. A plan may send these without any switch.
READ_ONLY_IDS = frozenset({
    wire.CAN_ID_QUERY_ACTIVE_TOOL, wire.CAN_ID_QUERY_VERSION, wire.CAN_ID_QUERY_ERROR_COUNTERS, wire.CAN_ID_FRAM_QUERY,
    wire.CAN_ID_SOLDER_FEEDER_POS, wire.CAN_ID_EXPANSION_DIAG0_REQ, wire.CAN_ID_THERMAL_STATS_QUERY,
    0x1A1, 0x1A3, 0x1A5, 0x1A7, 0x1A8, 0x1AD, 0x1AF, 0x1BA, 0x242, 0x251,
})
# Frames a plan never sends: the boot-loader and update protocol, the writes that change what the board is or stores, the
# slave link, the two magic-payload commands that erase or reset something, the PID settings of the heater (0x1B9) and the
# bootloader frames 0x7E9-0x7EF.
FORBIDDEN_IDS = frozenset(
    set(range(0x7F0, 0x800)) | set(range(0x210, 0x230)) | {0x131, 0x192, 0x1A0, 0x1A2, 0x1A4, 0x1A6, 0x1AC, 0x1AE, 0x1B9} | set(range(0x7E9, 0x7F0))
)

STEP_FIELDS = {
    "expect_tool": ({"tool"}, {"tool"}),
    "check_faults": (set(), set()),
    "query_version": (set(), {"min_version", "hardware_id"}),
    "selftest": (set(), set()),
    "send": ({"id", "data"}, {"keepalive_ms"}),
    "expect_frame": ({"id"}, {"within_ms", "length", "value"}),
    "wait": ({"ms"}, set()),
    "confirm": ({"text"}, set()),
}
COMMON_STEP_FIELDS = {"do", "label"}


class PlanError(ValueError):
    pass


@dataclass
class StepResult:
    index: int
    kind: str
    label: str
    outcome: str
    message: str


@dataclass
class PlanReport:
    name: str
    outcome: str = PASS
    steps: list[StepResult] = field(default_factory=list)
    firmware_version: str = ""
    tool_id: int | None = None
    trace: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def summary(self) -> str:
        counts = {key: sum(1 for s in self.steps if s.outcome == key) for key in (PASS, FAIL, UNKNOWN, ERROR, SKIPPED)}
        return (f"{self.outcome.upper()}: {counts[PASS]} passed, {counts[FAIL]} failed, {counts[UNKNOWN]} unknown, "
                f"{counts[ERROR]} errors, {counts[SKIPPED]} skipped")

    def log_text(self, plan_name: str | None = None) -> str:
        lines = [f"URTC Tester plan log - {plan_name or self.name}"]
        lines += [f"note: {n}" for n in self.notes]
        lines += self.trace
        lines += [f"STEP {s.index} {s.kind} {s.outcome.upper()} {s.message}" for s in self.steps]
        lines.append(self.summary())
        return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------------------------------------------------
# reading and checking a plan
# ---------------------------------------------------------------------------------------------------------------------
def load_plan(path: str | Path) -> dict:
    try:
        text = Path(path).read_text(encoding="utf-8-sig")   # an editor on Windows may add a byte-order mark
        plan = json.loads(text)
    except (OSError, ValueError, RecursionError) as exc:    # ValueError: not JSON, not UTF-8, or a number too long to read
        raise PlanError(f"cannot read the plan {path}: {exc}") from exc
    problems = validate_plan(plan)
    if problems:
        raise PlanError("the plan is not valid: " + "; ".join(problems))
    return plan


def _parse_id(value: object) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        number = value
    elif isinstance(value, str) and re.fullmatch(r"(0[xX][0-9A-Fa-f]{1,3}|[0-9]{1,4})", value.strip()):
        text = value.strip()
        number = int(text, 16) if text[:2].lower() == "0x" else int(text, 10)   # "010" is ten: base 0 would raise on it
    else:
        return None
    return number if 0 <= number <= 0x7FF else None


def _parse_data(value: object) -> bytes | None:
    if not isinstance(value, str):
        return None
    text = value.replace(" ", "")
    if len(text) % 2 or len(text) > 16 or not re.fullmatch(r"[0-9A-Fa-f]*", text):
        return None
    return bytes.fromhex(text)


def _version_tuple(text: str) -> tuple[int, int, int]:
    parts = [int(p) for p in text.split(".")]
    return parts[0], parts[1], parts[2] if len(parts) > 2 else 0


def validate_plan(plan: object) -> list[str]:
    """Every problem of a plan, as text; an empty list means the plan can be run."""
    problems: list[str] = []
    if not isinstance(plan, dict):
        return ["the plan must be a JSON object"]
    unknown = set(plan) - {"format", "name", "description", "actuation", "steps"}
    if unknown:
        problems.append(f"unknown plan fields: {', '.join(sorted(unknown))}")
    if plan.get("format") != PLAN_FORMAT:
        problems.append(f"format must be {PLAN_FORMAT}")
    name = plan.get("name")
    if not isinstance(name, str) or not NAME_PATTERN.fullmatch(name):
        problems.append("name must be 1 to 64 letters, digits, '.', '_' or '-' (it names the result files)")
    if "description" in plan and not isinstance(plan["description"], str):
        problems.append("description must be text")
    if "actuation" in plan and not isinstance(plan["actuation"], bool):
        problems.append("actuation must be true or false")
    steps = plan.get("steps")
    if not isinstance(steps, list) or not 1 <= len(steps) <= MAX_STEPS:
        problems.append(f"steps must be a list of 1 to {MAX_STEPS} steps")
        return problems
    for number, step in enumerate(steps, start=1):
        where = f"step {number}"
        if not isinstance(step, dict):
            problems.append(f"{where}: must be an object")
            continue
        kind = step.get("do")
        if not isinstance(kind, str) or kind not in STEP_FIELDS:
            problems.append(f"{where}: unknown 'do' {kind!r}")
            continue
        required, optional = STEP_FIELDS[kind]
        missing = required - set(step)
        extra = set(step) - required - optional - COMMON_STEP_FIELDS
        if missing:
            problems.append(f"{where} ({kind}): missing {', '.join(sorted(missing))}")
        if extra:
            problems.append(f"{where} ({kind}): unknown fields {', '.join(sorted(extra))}")
        if "label" in step and (not isinstance(step["label"], str) or len(step["label"]) > 80):
            problems.append(f"{where}: label must be text of at most 80 characters")
        problems += _validate_step(where, kind, step, plan.get("actuation") is True)
    return problems


def _validate_step(where: str, kind: str, step: dict, plan_actuates: bool) -> list[str]:
    problems: list[str] = []
    tool = step.get("tool")
    if kind == "expect_tool" and (isinstance(tool, bool) or not isinstance(tool, int) or tool not in TOOL_NAMES):
        problems.append(f"{where}: tool must be one of the tool ids 0 to {max(TOOL_NAMES)}")
    if kind == "query_version":
        if "min_version" in step and not (isinstance(step["min_version"], str) and VERSION_PATTERN.fullmatch(step["min_version"])):
            problems.append(f"{where}: min_version must look like 0.3 or 0.3.5")
        if "hardware_id" in step and not (isinstance(step["hardware_id"], str) and re.fullmatch(r"0[xX][0-9A-Fa-f]{1,8}", step["hardware_id"])):
            problems.append(f"{where}: hardware_id must look like 0x0303CC01")
    if kind == "send":
        can_id, data = _parse_id(step.get("id")), _parse_data(step.get("data"))
        if can_id is None:
            problems.append(f"{where}: id must be a CAN identifier (0 to 0x7FF)")
        elif can_id in FORBIDDEN_IDS:
            problems.append(f"{where}: 0x{can_id:03X} is never sent by a plan (boot-loader, update, configuration or erase frame)")
        elif can_id not in READ_ONLY_IDS and not plan_actuates:
            problems.append(f"{where}: 0x{can_id:03X} is not a query; a plan that sends it must say \"actuation\": true")
        if data is None:
            problems.append(f"{where}: data must be hex text of at most 8 bytes")
        if "keepalive_ms" in step:
            keep = step["keepalive_ms"]
            if isinstance(keep, bool) or not isinstance(keep, int) or not MIN_KEEPALIVE_MS <= keep <= MAX_KEEPALIVE_MS:
                problems.append(f"{where}: keepalive_ms must be {MIN_KEEPALIVE_MS} to {MAX_KEEPALIVE_MS}")
            elif can_id in READ_ONLY_IDS:
                problems.append(f"{where}: keepalive_ms is for commands, not for a query")
    if kind == "expect_frame":
        if _parse_id(step.get("id")) is None:
            problems.append(f"{where}: id must be a CAN identifier (0 to 0x7FF)")
        within = step.get("within_ms", DEFAULT_WITHIN_MS)
        if isinstance(within, bool) or not isinstance(within, int) or not 1 <= within <= MAX_WAIT_MS:
            problems.append(f"{where}: within_ms must be 1 to {MAX_WAIT_MS}")
        if "length" in step and (isinstance(step["length"], bool) or not isinstance(step["length"], int) or not 0 <= step["length"] <= 8):
            problems.append(f"{where}: length must be 0 to 8")
        value: Any = step.get("value")
        if "value" in step:
            ok = isinstance(value, dict) and set(value) <= {"offset", "width", "min", "max"} and {"offset", "width"} <= set(value)
            ok = ok and all(isinstance(value[k], int) and not isinstance(value[k], bool) for k in value)
            ok = ok and 0 <= value.get("offset", -1) <= 7 and 1 <= value.get("width", 0) <= 4 and value["offset"] + value["width"] <= 8
            ok = ok and ("min" in value or "max" in value)
            if not ok:
                problems.append(f"{where}: value needs offset (0-7), width (1-4) and a min and/or max")
    if kind == "wait":
        ms = step.get("ms")
        if isinstance(ms, bool) or not isinstance(ms, int) or not 0 <= ms <= MAX_WAIT_MS:
            problems.append(f"{where}: ms must be 0 to {MAX_WAIT_MS}")
    if kind == "confirm" and not (isinstance(step.get("text"), str) and 1 <= len(step["text"]) <= 200):
        problems.append(f"{where}: text must be 1 to 200 characters")
    return problems


# ---------------------------------------------------------------------------------------------------------------------
# the bus, as the runner sees it
# ---------------------------------------------------------------------------------------------------------------------
class Bus:
    """A transport with a clock, a buffer of the frames that arrived and a trace of everything that went by."""

    def __init__(self, transport, trace: list[str], clock: Callable[[], float], sleep: Callable[[float], None]) -> None:
        self.transport = transport
        self.trace = trace
        self.clock = clock
        self.sleep = sleep
        self.start = clock()
        self.buffer: list[tuple[int, bytes]] = []
        self.trimmed = 0  # frames that left the front of the buffer so far: a position counted from the start of the run stays valid when the buffer is cut
        self.sent_beyond_queries = False
        # commands the firmware drops again if they are not repeated (the watchdog of a heater, a drill or a laser): id -> [data, period, next due]
        self.keepalive: dict[int, list] = {}

    def _stamp(self) -> str:
        return f"[{(self.clock() - self.start) * 1000.0:9.1f}]"

    def send(self, can_id: int, data: bytes = b"", clear: bool = True) -> None:
        if clear:
            self.trimmed += len(self.buffer)
            self.buffer.clear()
        self.keepalive.pop(can_id, None)  # a new order for this identifier replaces the one that was being repeated
        self.trace.append(f"{self._stamp()} TX 0x{can_id:03X} {data.hex().upper()}")
        self.transport.send_frame(can_id, data)
        if can_id not in READ_ONLY_IDS:
            self.sent_beyond_queries = True

    def set_keepalive(self, can_id: int, data: bytes, period: float) -> None:
        """Repeat this command every ``period`` seconds while the plan waits. An order of all zeros is not repeated: off needs no refresh."""
        if any(data):
            self.keepalive[can_id] = [bytes(data), period, self.clock() + period]

    def _refresh(self) -> None:
        now = self.clock()
        for can_id, item in self.keepalive.items():
            if now >= item[2]:
                self.trace.append(f"{self._stamp()} TX 0x{can_id:03X} {item[0].hex().upper()} (repeated)")
                self.transport.send_frame(can_id, item[0])
                item[2] = now + item[1]

    def _pump(self, deadline: float) -> bool:
        self._refresh()
        remaining = deadline - self.clock()
        if remaining <= 0:
            return False
        frame = self.transport.read_frame(min(0.05, remaining))
        if frame is None:
            self.sleep(0.002)
            return True
        can_id, data = frame[0], bytes(frame[1])
        self.trace.append(f"{self._stamp()} RX 0x{can_id:03X} {data.hex().upper()}")
        self.buffer.append((can_id, data))
        if len(self.buffer) > 2000:
            del self.buffer[:1000]
            self.trimmed += 1000
        return True

    def position(self) -> int:
        """The place after the last frame held, counted from the start of the run (it does not move back when the buffer is cut)."""
        return self.trimmed + len(self.buffer)

    def since(self, position: int) -> list[tuple[int, bytes]]:
        """The frames held that came after ``position`` (a value of ``position()``); the ones already cut away are gone."""
        return self.buffer[max(0, position - self.trimmed):]

    def wait_for(self, can_id: int, timeout: float) -> bytes | None:
        deadline = self.clock() + timeout
        scanned = self.trimmed
        while True:
            for frame_id, data in self.since(scanned):
                if frame_id == can_id:
                    return data
            scanned = self.position()
            if not self._pump(deadline):
                for frame_id, data in self.since(scanned):
                    if frame_id == can_id:
                        return data
                return None

    def drain(self, seconds: float) -> None:
        deadline = self.clock() + seconds
        while self._pump(deadline):
            pass

    def exchange(self, send: tuple[int, bytes] | None, expect_id: int, timeout: float) -> bytes | None:
        """The primitive of the self-test: put ``send`` on the bus and return the first frame with ``expect_id`` that follows."""
        if send is not None:
            self.send(send[0], bytes(send[1]))
        return self.wait_for(expect_id, timeout)

    def frames(self, can_id: int) -> list[tuple[int, bytes]]:
        return [f for f in self.buffer if f[0] == can_id]


# ---------------------------------------------------------------------------------------------------------------------
# the runner
# ---------------------------------------------------------------------------------------------------------------------
# The text of every message a step gives, in English. A window shows the same message in the language of the program through its key
# (``translate_message``); reports, logs and the command line keep this English text.
MESSAGES = {
    "QT_PM_NOT_RUN": "not run",
    "QT_PM_NO_TOOL_ANSWER": "no answer to the active-tool query (0x110)",
    "QT_PM_WRONG_TOOL": "the board runs tool {have}, the plan expects {want}",
    "QT_PM_TOOL": "tool {have}",
    "QT_PM_REPORTED": "reported: {faults}",
    "QT_PM_FAULT_SYSTEM": "system_error",
    "QT_PM_FAULT_CAN": "can_error",
    "QT_PM_FAULT_THERMAL": "thermal fault {name}",
    "QT_PM_FAULT_WATCHDOG": "the last reset was the watchdog",
    "QT_PM_NO_FAULT": "no fault reported",
    "QT_PM_NO_VERSION_ANSWER": "no answer to the version query (0x7F8)",
    "QT_PM_BAD_VERSION": "the version answer is not a valid 0x7F9",
    "QT_PM_BOOTLOADER": "the board answered from its boot-loader (version {version}), not from the application",
    "QT_PM_WRONG_HARDWARE": "hardware id {have}, the plan expects {want}",
    "QT_PM_OLD_FIRMWARE": "firmware {version} is older than {minimum}",
    "QT_PM_VERSION_OK": "application {version}, hardware {hardware}",
    "QT_PM_NOTHING_TO_TEST": "no answer to the active-tool query (0x110): nothing to test",
    "QT_PM_SELFTEST_FAILED": "{failed} of the self-test checks failed for tool {tool}",
    "QT_PM_SELFTEST_OK": "self-test of tool {tool} passed",
    "QT_PM_SELFTEST_UNKNOWN": "self-test of tool {tool} could not decide: {unknown} check(s) have no evidence either way",
    "QT_PM_NO_ACTUATION": "{id} is not a query and the operator did not allow actuation (--allow-actuation)",
    "QT_PM_DANGEROUS_REFUSED": "{id} is a dangerous identifier (it changes what the board is: the bootloader, an update, an erase or a setting that is kept) and \"plan_dangerous_ids\" is \"refuse\" in urtc_config.json.",
    "QT_PM_DANGEROUS_ASK": "The plan is about to send {id}, which changes what the board is (the bootloader, an update, an erase or a setting that is kept). Send it?",
    "QT_PM_LISTEN_ONLY": "the bus was opened listen-only: nothing can be sent",
    "QT_PM_SENT": "sent {id} {data}",
    "QT_PM_SENT_REPEATED": "sent {id} {data}, repeated every {ms} ms",
    "QT_PM_FRAME_OK": "{id} {data}",
    "QT_PM_NO_FRAME": "no frame {id} within {ms} ms",
    "QT_PM_FRAME_BAD": "{id} {data}: {problem}",
    "QT_PM_LENGTH": "length {have}, expected {want}",
    "QT_PM_TOO_SHORT": "too short ({have} bytes) for the field at offset {offset}",
    "QT_PM_BELOW": "value {value} is below {limit}",
    "QT_PM_ABOVE": "value {value} is above {limit}",
    "QT_PM_WAITED": "waited {ms} ms",
    "QT_PM_NEEDS_PERSON": "a person has to confirm this step and none is there (use --assume-yes only when someone has looked)",
    "QT_PM_CONFIRMED": "the operator confirmed",
    "QT_PM_NOT_CONFIRMED": "the operator did not confirm",
    "QT_PM_ALL_OFF_LISTEN": "all-off not sent: the bus was opened listen-only",
    "QT_PM_ALL_OFF": "all outputs switched off after the plan ({failed} frames could not be sent)",
}


class Msg(str):
    """A message in English that remembers its key and values, so a window can say it in another language."""

    key: str
    params: dict

    def __new__(cls, key: str, **params: Any) -> "Msg":
        plain = {name: (", ".join(str(item) for item in value) if isinstance(value, (list, tuple)) else value) for name, value in params.items()}
        text = super().__new__(cls, MESSAGES[key].format(**plain))
        text.key = key
        text.params = params
        return text


def translate_message(message: str, translate: Callable[..., str]) -> str:
    """``message`` in the language of ``translate`` (the window's ``_``); a text that is not a ``Msg`` (an exception) is returned as it is."""
    if not isinstance(message, Msg):
        return str(message)
    values: dict = {}
    for name, value in message.params.items():
        if isinstance(value, (list, tuple)):
            values[name] = ", ".join(translate_message(item, translate) for item in value)
        else:
            values[name] = translate_message(value, translate) if isinstance(value, Msg) else value
    return translate(message.key, **values)


Confirm = Callable[[str], bool]


def run_plan(plan: dict, transport, *, allow_actuation: bool = False, confirm: Confirm | None = None, clock: Callable[[], float] = time.monotonic,
             sleep: Callable[[float], None] = time.sleep, stop: Callable[[], bool] = lambda: False, listen_only: bool = False,
             progress: Callable[[StepResult], None] | None = None) -> PlanReport:
    """Run the steps of an already valid plan. A step that fails does not stop the plan, an error (the board did not answer at all
    when it had to, a refused actuation, an operator who is not there) ends it; the outputs are switched off afterwards.
    ``progress`` is called with the result of each step as soon as it is known (a window shows the plan while it runs)."""
    problems = validate_plan(plan)
    if problems:
        raise PlanError("the plan is not valid: " + "; ".join(problems))
    report = PlanReport(name=plan["name"])
    bus = Bus(transport, report.trace, clock, sleep)
    state: dict = {"tool": None}
    ended = False
    try:
        for number, step in enumerate(plan["steps"], start=1):
            kind = step["do"]
            label = step.get("label", "")
            if ended or stop():
                report.steps.append(StepResult(number, kind, label, SKIPPED, Msg("QT_PM_NOT_RUN")))
                _tell(progress, report.steps[-1])
                continue
            try:
                outcome, message = _RUNNERS[kind](step, bus, state, plan, allow_actuation, confirm, listen_only)
            except _StepError as exc:
                outcome, message = ERROR, (exc.args[0] if exc.args and isinstance(exc.args[0], Msg) else str(exc))
            except Exception as exc:  # a transport that fails mid-plan is an error of that step, not a crash
                outcome, message = ERROR, f"{type(exc).__name__}: {exc}"
            report.steps.append(StepResult(number, kind, label, outcome, message))
            _tell(progress, report.steps[-1])
            if outcome == ERROR:
                ended = True
    finally:
        if bus.sent_beyond_queries:
            report.notes.append(_all_off(bus, listen_only))
    report.tool_id = state.get("tool")
    report.firmware_version = state.get("firmware", "")
    if any(s.outcome == ERROR for s in report.steps):
        report.outcome = ERROR
    elif any(s.outcome == FAIL for s in report.steps):
        report.outcome = FAIL
    elif any(s.outcome == SKIPPED for s in report.steps):
        report.outcome = ERROR
    elif any(s.outcome == UNKNOWN for s in report.steps):
        report.outcome = UNKNOWN  # nothing failed, but the evidence does not say pass either
    return report


def _tell(progress: Callable[[StepResult], None] | None, result: StepResult) -> None:
    """A window that shows the steps while they run must never break the plan it shows."""
    if progress is None:
        return
    try:
        progress(result)
    except Exception:
        pass


def _all_off(bus: Bus, listen_only: bool) -> str:
    if listen_only:
        return Msg("QT_PM_ALL_OFF_LISTEN")
    failed = 0
    bus.keepalive.clear()
    for can_id, data in protocol.all_off_frames():
        try:
            bus.send(can_id, data, clear=False)
        except Exception:
            failed += 1
    return Msg("QT_PM_ALL_OFF", failed=failed)


class _StepError(Exception):
    pass


def _tool_name(tool_id: int) -> str:
    return f"{tool_id} ({TOOL_NAMES.get(tool_id, '?')})"


def _quick_state(bus: Bus, state: dict) -> dict | None:
    data = bus.exchange((wire.CAN_ID_QUERY_ACTIVE_TOOL, b""), wire.CAN_ID_ACTIVE_TOOL_RESP, 1.0)
    if data is None:
        return None
    quick = decode_quick_state(bytes(data))
    if quick is not None:
        state["tool"] = quick["tool_id"]
    return quick


def _run_expect_tool(step, bus, state, plan, allow_actuation, confirm, listen_only):
    quick = _quick_state(bus, state)
    if quick is None:
        return FAIL, Msg("QT_PM_NO_TOOL_ANSWER")
    if quick["tool_id"] != step["tool"]:
        return FAIL, Msg("QT_PM_WRONG_TOOL", have=_tool_name(quick["tool_id"]), want=_tool_name(step["tool"]))
    return PASS, Msg("QT_PM_TOOL", have=_tool_name(quick["tool_id"]))


def _run_check_faults(step, bus, state, plan, allow_actuation, confirm, listen_only):
    quick = _quick_state(bus, state)
    if quick is None:
        return FAIL, Msg("QT_PM_NO_TOOL_ANSWER")
    found = [Msg(key) for name, key in (("system_error", "QT_PM_FAULT_SYSTEM"), ("can_error", "QT_PM_FAULT_CAN")) if quick[name]]
    if quick["thermal_fault"]:
        found.append(Msg("QT_PM_FAULT_THERMAL", name=quick["thermal_fault_name"]))
    if quick["watchdog_reset"]:
        found.append(Msg("QT_PM_FAULT_WATCHDOG"))
    return (FAIL, Msg("QT_PM_REPORTED", faults=found)) if found else (PASS, Msg("QT_PM_NO_FAULT"))


def _run_query_version(step, bus, state, plan, allow_actuation, confirm, listen_only):
    bus.send(wire.CAN_ID_QUERY_VERSION, b"\x00")
    first = bus.wait_for(wire.CAN_ID_VERSION_RESPONSE, 1.0)
    if first is None:
        return FAIL, Msg("QT_PM_NO_VERSION_ANSWER")
    bus.drain(0.1)  # the patch frame follows right behind
    answer = parse_version_answer(bus.buffer)
    if answer is None:
        return FAIL, Msg("QT_PM_BAD_VERSION")
    text = f"{answer['major']}.{answer['minor']}" + (f".{answer['patch']}" if answer["patch"] is not None else "")
    state["firmware"] = text
    if answer["responder"] != "application":
        return FAIL, Msg("QT_PM_BOOTLOADER", version=text)
    if "hardware_id" in step and int(answer["hardware_id"], 16) != int(step["hardware_id"], 16):
        return FAIL, Msg("QT_PM_WRONG_HARDWARE", have=answer["hardware_id"], want=step["hardware_id"])
    if "min_version" in step:
        have = (answer["major"], answer["minor"], answer["patch"] or 0)
        if have < _version_tuple(step["min_version"]):
            return FAIL, Msg("QT_PM_OLD_FIRMWARE", version=text, minimum=step["min_version"])
    return PASS, Msg("QT_PM_VERSION_OK", version=text, hardware=answer["hardware_id"])


def _run_selftest(step, bus, state, plan, allow_actuation, confirm, listen_only):
    if state.get("tool") is None:
        quick = _quick_state(bus, state)
        if quick is None:
            return FAIL, Msg("QT_PM_NOTHING_TO_TEST")
    result = tester_selftest.run_self_test(state["tool"], bus.exchange, timeout=1.0)
    for line in result.lines:
        bus.trace.append(f"           {line}")
    if result.failed:
        return FAIL, Msg("QT_PM_SELFTEST_FAILED", failed=result.failed, tool=_tool_name(state["tool"]))
    if result.verdict != tester_selftest.PASS:
        return UNKNOWN, Msg("QT_PM_SELFTEST_UNKNOWN", unknown=result.unknown, tool=_tool_name(state["tool"]))
    return PASS, Msg("QT_PM_SELFTEST_OK", tool=_tool_name(state["tool"]))


def _run_send(step, bus, state, plan, allow_actuation, confirm, listen_only):
    can_id, data = _parse_id(step["id"]), _parse_data(step["data"])
    if can_id not in READ_ONLY_IDS:
        if not allow_actuation:
            raise _StepError(Msg("QT_PM_NO_ACTUATION", id=f"0x{can_id:03X}"))
        if listen_only:
            raise _StepError(Msg("QT_PM_LISTEN_ONLY"))
        # an identifier that changes what the board is (the same rule as the gateway): sent, asked about or refused, as plan_dangerous_ids says
        if PLAN_DANGEROUS_IDS != "allow" and _dangerous.dangerous_reason(can_id, wire.MESSAGES):
            if PLAN_DANGEROUS_IDS == "refuse":
                raise _StepError(Msg("QT_PM_DANGEROUS_REFUSED", id=f"0x{can_id:03X}"))
            asked, _why = _run_confirm({"text": str(Msg("QT_PM_DANGEROUS_ASK", id=f"0x{can_id:03X}"))}, bus, state, plan, allow_actuation, confirm, listen_only)
            if asked != PASS:
                raise _StepError(Msg("QT_PM_NOT_CONFIRMED"))
    bus.send(can_id, data)
    if "keepalive_ms" in step:
        bus.set_keepalive(can_id, data, step["keepalive_ms"] / 1000.0)
    if "keepalive_ms" in step and any(data):
        return PASS, Msg("QT_PM_SENT_REPEATED", id=f"0x{can_id:03X}", data=data.hex().upper(), ms=step["keepalive_ms"])
    return PASS, Msg("QT_PM_SENT", id=f"0x{can_id:03X}", data=data.hex().upper())


def _run_expect_frame(step, bus, state, plan, allow_actuation, confirm, listen_only):
    can_id = _parse_id(step["id"])
    within = step.get("within_ms", DEFAULT_WITHIN_MS) / 1000.0
    deadline = bus.clock() + within
    seen = bus.trimmed
    while True:
        for frame_id, data in bus.since(seen):
            if frame_id == can_id and _frame_problem(step, data) is None:
                return PASS, Msg("QT_PM_FRAME_OK", id=f"0x{can_id:03X}", data=data.hex().upper())
        seen = bus.position()
        if bus.clock() >= deadline:
            break
        if not bus._pump(deadline):
            break
    last = bus.frames(can_id)
    if not last:
        return FAIL, Msg("QT_PM_NO_FRAME", id=f"0x{can_id:03X}", ms=step.get("within_ms", DEFAULT_WITHIN_MS))
    return FAIL, Msg("QT_PM_FRAME_BAD", id=f"0x{can_id:03X}", data=last[-1][1].hex().upper(), problem=_frame_problem(step, last[-1][1]))


def _frame_problem(step: dict, data: bytes) -> Msg | None:
    if "length" in step and len(data) != step["length"]:
        return Msg("QT_PM_LENGTH", have=len(data), want=step["length"])
    value = step.get("value")
    if value:
        end = value["offset"] + value["width"]
        if len(data) < end:
            return Msg("QT_PM_TOO_SHORT", have=len(data), offset=value["offset"])
        number = int.from_bytes(data[value["offset"]:end], "big")
        if "min" in value and number < value["min"]:
            return Msg("QT_PM_BELOW", value=number, limit=value["min"])
        if "max" in value and number > value["max"]:
            return Msg("QT_PM_ABOVE", value=number, limit=value["max"])
    return None


def _run_wait(step, bus, state, plan, allow_actuation, confirm, listen_only):
    bus.drain(step["ms"] / 1000.0)
    return PASS, Msg("QT_PM_WAITED", ms=step["ms"])


def _run_confirm(step, bus, state, plan, allow_actuation, confirm, listen_only):
    if confirm is None:
        raise _StepError(Msg("QT_PM_NEEDS_PERSON"))
    box: dict = {}

    def ask() -> None:
        try:
            box["answer"] = confirm(step["text"])
        except BaseException as exc:  # handed to the plan thread below
            box["error"] = exc

    worker = threading.Thread(target=ask, name="urtc-tester-plan-confirm", daemon=True)
    worker.start()
    while worker.is_alive():  # the commands that need a refresh keep being refreshed while a person looks
        bus.drain(0.05)
    worker.join()
    if "error" in box:
        raise box["error"]
    answer = box["answer"]
    bus.trace.append(f"           operator asked: {step['text']} -> {'yes' if answer else 'no'}")
    return (PASS, Msg("QT_PM_CONFIRMED")) if answer else (FAIL, Msg("QT_PM_NOT_CONFIRMED"))


_RUNNERS = {
    "expect_tool": _run_expect_tool,
    "check_faults": _run_check_faults,
    "query_version": _run_query_version,
    "selftest": _run_selftest,
    "send": _run_send,
    "expect_frame": _run_expect_frame,
    "wait": _run_wait,
    "confirm": _run_confirm,
}
