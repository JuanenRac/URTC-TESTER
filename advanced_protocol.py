# =============================================================================
# URTC Tester - Pure encoders for the migrated Qt Quick control families
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Pure CAN payload encoders used as hardware-free migration evidence.

No transport is imported here. Tests can therefore prove payload boundaries
and safe-off frames on a normal host without PySide6, serial hardware or a
CAN adapter.
"""
from __future__ import annotations

import struct

from urtc_can import protocol
from tester_config import (
    AOI_STROBE_MAX_MS,
    SETPOINT_MAX_C,
    CAN_ID_3DP_HOTEND_FAN_CMD,
    CAN_ID_3DP_LAYER_FAN_CMD,
    CAN_ID_3DP_THERMAL_MOTION,
    CAN_ID_AOI_CMD,
    CAN_ID_CRIMPING_CMD,
    CAN_ID_DRILL_CMD,
    CAN_ID_ELECTROMAGNET_CMD,
    CAN_ID_HOTAIR_CMD,
    CAN_ID_LASER_CMD,
    CAN_ID_MOTION_CMD,
    CAN_ID_PASTE_JETTING_CONFIG,
    CAN_ID_PASTE_JETTING_PULSE,
    CAN_ID_SOLDER_SETPOINT,
    CAN_ID_SPOT_WELD_CMD,
    CAN_ID_ULTRASONIC_WELD_CMD,
    CAN_ID_UV_CURING_CMD,
    CAN_ID_VACUUM_TELEMETRY,
    CAN_ID_DRILL_TELEMETRY,
    CAN_ID_AOI_TELEMETRY,
    CAN_ID_LASER_TELEMETRY,
    CAN_ID_3DP_HOTEND_TELEM,
    CAN_ID_3DP_LAYER_FAN_RPM,
    CAN_ID_3DP_HOTEND_FAN_RPM,
    CAN_ID_GLOBAL_STATUS,
    EXPANSION_BOARD_TYPES,
    MLX_SENSOR_VARIANTS,
    TOOL_NAMES,
)


def plain_text_number(value: object) -> bool:
    """False for a text that int() would read although it is not written with ASCII digits: a digit group with an underscore (``1_0``) or the digits
    of another script. Anything that is not a text is left to the caller."""
    return not isinstance(value, str) or (value.isascii() and "_" not in value)


def bounded_int(value: str | int, minimum: int, maximum: int) -> int:
    """Parse an operator value STRICTLY for the protocol boundary; reject
    anything malformed or out of range rather than silently reinterpreting
    it as a different, valid command.

    this used to silently CLAMP an out-of-range value into range
    (e.g. a garbled 999999 step count became the protocol's own maximum -
    a real, different command, not an error). A UI widget offering a
    bounded spinbox/slider is a real, separate reason a value might want
    clamping for DISPLAY - see clamp_for_display() below - but the wire
    encoder itself must never turn invalid input into a different valid
    frame. isinstance(value, bool) is checked before int() even though
    bool is a subclass of int in Python (int(True) == 1) - a literal
    True/False is never a meaningful count/duration/channel value here.
    """
    if isinstance(value, bool):
        raise ValueError("value must be an integer, not a boolean")
    try:
        parsed = int(value) if plain_text_number(value) else int("x")
    except (TypeError, ValueError) as exc:
        raise ValueError("value must be an integer") from exc
    if not (minimum <= parsed <= maximum):
        raise ValueError(f"value {parsed} is out of range [{minimum}, {maximum}]")
    return parsed


def clamp_for_display(value: str | int, minimum: int, maximum: int) -> int:
    """The clamping behavior bounded_int() used to have, explicitly kept
    for a UI widget's own on-screen bound (e.g. a live slider readout
    that should never show a value outside its travel) - never used to
    build a real CAN frame. See bounded_int()'s own docstring for why
    those two purposes must not share one function."""
    if isinstance(value, bool):
        raise ValueError("value must be an integer, not a boolean")
    try:
        parsed = int(value) if plain_text_number(value) else int("x")
    except (TypeError, ValueError) as exc:
        raise ValueError("value must be an integer") from exc
    return min(maximum, max(minimum, parsed))


def _direction_byte(direction: str, label_for_0x01: str, label_for_0x00: str) -> int:
    """Strictly validates `direction` against the exact two labels this
    command supports, preserving each call site's own real, pre-existing
    byte assignment (which label was 0x01 vs 0x00 is a real protocol
    detail, not something this helper gets to choose). the
    old `0x01 if direction == X else 0x00` pattern let ANY unrecognized
    value (a typo, wrong case, a bool, a stray number) silently fall
    through to the 'else' branch and encode as the OTHER, opposite,
    equally-valid physical direction - the protocol boundary must reject
    that outright instead, even though the real UI only ever offers
    these two labels through an enum control (a UI constraint is not a
    protocol-boundary guarantee)."""
    if direction == label_for_0x01:
        return 0x01
    if direction == label_for_0x00:
        return 0x00
    raise ValueError(f"unknown direction {direction!r}: expected {label_for_0x01!r} or {label_for_0x00!r}")


def motion_frame(profile_id: int, direction: str, steps: str | int) -> tuple[int, bytes]:
    if profile_id not in {0, 1, 2, 3, 6, 7, 12, 16, 21}:
        raise ValueError("profile does not support one-shot motion")
    count = bounded_int(steps, 1, 0xFFFFFFFF)
    command = CAN_ID_CRIMPING_CMD if profile_id == 21 else CAN_ID_MOTION_CMD
    return command, bytes([_direction_byte(direction, "forward", "reverse")]) + struct.pack(">I", count)


def drill_frame(speed: str | int, direction: str) -> tuple[int, bytes]:
    # Original encoding preserved exactly: "counter-clockwise" -> 0x01, "clockwise" -> 0x00.
    return CAN_ID_DRILL_CMD, bytes([bounded_int(speed, 0, 255), _direction_byte(direction, "counter-clockwise", "clockwise")])


def aoi_frame(mode: str, period_ms: str | int) -> tuple[int, bytes]:
    mode_byte = {"off": 0x00, "strobe": 0x01, "continuous": 0x02}.get(mode)
    if mode_byte is None:
        raise ValueError("unknown AOI mode")
    return CAN_ID_AOI_CMD, bytes([mode_byte]) + struct.pack(">H", bounded_int(period_ms, 1, AOI_STROBE_MAX_MS))


def magnet_frame(energized: bool) -> tuple[int, bytes]:
    return CAN_ID_ELECTROMAGNET_CMD, bytes([0x01 if energized else 0x00])


def weld_frame(profile_id: int, duration_ms: str | int) -> tuple[int, bytes]:
    command = {14: CAN_ID_SPOT_WELD_CMD, 24: CAN_ID_ULTRASONIC_WELD_CMD}.get(profile_id)
    if command is None:
        raise ValueError("profile does not support weld pulse")
    return command, b"\x01" + struct.pack(">H", bounded_int(duration_ms, 1, 2000))


def paste_config_frame(channel: str | int, frequency_hz: str | int) -> tuple[int, bytes]:
    return CAN_ID_PASTE_JETTING_CONFIG, bytes([bounded_int(channel, 0, 3)]) + struct.pack(">H", bounded_int(frequency_hz, 1, 65535))


def paste_pulse_frame(channel: str | int, duty: str | int, duration_ms: str | int) -> tuple[int, bytes]:
    return CAN_ID_PASTE_JETTING_PULSE, bytes([
        bounded_int(channel, 0, 3),
        bounded_int(duty, 0, 100),
        bounded_int(duration_ms, 1, 255),   # 0 would be a continuous pulse that nothing here can stop (CANBUS.TXT 0x231)
    ])


def printer_frame(action: str, first: str | int, second: str | int) -> tuple[int, bytes]:
    if action == "hotend_fan":
        return CAN_ID_3DP_HOTEND_FAN_CMD, bytes([bounded_int(first, 0, 255)])
    if action == "extruder":
        return (
            CAN_ID_3DP_THERMAL_MOTION,
            struct.pack(">H", bounded_int(second, 0, 300))
            + b"\x01"
            + bounded_int(first, 0, 0xFFFFFF).to_bytes(3, "big"),
        )
    raise ValueError("unknown printer action")


def watchdog_frames(kind: str, first: str | int, second: str | int, heater_only: bool = False) -> tuple[tuple[int, bytes], tuple[int, bytes], float]:
    """Return (refresh frame, safe-off frame, interval seconds).

    ``heater_only`` (the printer heater only): the refresh is the frame of 2 bytes of 0x170, the setpoint alone, which leaves the extruder as it was; the frame of
    6 bytes with 0 steps stops the extruder, so with it the keepalive cancelled every move of the extruder every 150 ms. A head whose firmware does not know the short
    frame ignores it, and its watchdog would then cut the heater: that is why it is a switch (``keepalive.printer_heater_only_frame``) that is off by default. The safe-off
    frame is always the long one, which is the one that also stops the extruder."""
    if kind == "solder":
        return (CAN_ID_SOLDER_SETPOINT, struct.pack(">H", bounded_int(first, 0, SETPOINT_MAX_C))), (CAN_ID_SOLDER_SETPOINT, b"\x00\x00"), 0.15
    if kind == "laser":
        return (CAN_ID_LASER_CMD, bytes([bounded_int(first, 0, 255), 0x01 if bounded_int(second, 0, 1) else 0x00])), (CAN_ID_LASER_CMD, b"\x00\x00"), 0.15
    if kind == "printer_heater" and heater_only:
        return (CAN_ID_3DP_THERMAL_MOTION, struct.pack(">H", bounded_int(first, 0, 300))), (CAN_ID_3DP_THERMAL_MOTION, b"\x00\x00\x01\x00\x00\x00"), 0.15
    if kind == "printer_heater":
        return (CAN_ID_3DP_THERMAL_MOTION, struct.pack(">H", bounded_int(first, 0, 300)) + b"\x01\x00\x00\x00"), (CAN_ID_3DP_THERMAL_MOTION, b"\x00\x00\x01\x00\x00\x00"), 0.15
    if kind == "drill":
        return (CAN_ID_DRILL_CMD, bytes([bounded_int(first, 0, 255), 0x01 if bounded_int(second, 0, 1) else 0x00])), (CAN_ID_DRILL_CMD, b"\x00\x00"), 0.15
    if kind == "layer_fan":
        return (CAN_ID_3DP_LAYER_FAN_CMD, bytes([bounded_int(first, 0, 255)])), (CAN_ID_3DP_LAYER_FAN_CMD, b"\x00"), 0.4
    if kind == "uv":
        return (CAN_ID_UV_CURING_CMD, bytes([bounded_int(first, 0, 255)])), (CAN_ID_UV_CURING_CMD, b"\x00"), 0.15
    if kind == "hotair":
        return (CAN_ID_HOTAIR_CMD, struct.pack(">H", bounded_int(first, 0, SETPOINT_MAX_C)) + bytes([bounded_int(second, 0, 255)])), (CAN_ID_HOTAIR_CMD, b"\x00\x00\x00"), 0.15
    raise ValueError("unknown watchdog family")


def all_off_frames() -> list[tuple[int, bytes]]:
    """Every "off" the firmware understands, whatever tool is fitted: the software emergency stop sends all of them.

    Heaters get 0 degrees, the laser, drill and UV driver get 0, the plain steppers and the crimping actuator get 0 steps (the firmware's order to stop), the layer fan
    stops and the electromagnet is released. The hotend fan is deliberately not here: stopping it while the nozzle is still hot would make things worse.
    """
    return [
        (CAN_ID_3DP_THERMAL_MOTION, b"\x00\x00\x00\x00\x00"),
        (CAN_ID_SOLDER_SETPOINT, b"\x00\x00"),
        (CAN_ID_HOTAIR_CMD, b"\x00\x00\x00"),
        (CAN_ID_LASER_CMD, b"\x00\x00"),
        (CAN_ID_DRILL_CMD, b"\x00\x00"),
        (CAN_ID_UV_CURING_CMD, b"\x00"),
        (CAN_ID_3DP_LAYER_FAN_CMD, b"\x00"),
        (CAN_ID_ELECTROMAGNET_CMD, b"\x00"),
        (CAN_ID_MOTION_CMD, b"\x00\x00\x00\x00\x00"),
        (CAN_ID_CRIMPING_CMD, b"\x00\x00\x00\x00\x00"),
    ]


def global_status_frame(
    status_rgb: tuple[str | int, str | int, str | int],
    night_mode: str,
    ring_rgb: tuple[str | int, str | int, str | int],
    ring_on: bool,
) -> tuple[int, bytes]:
    """CAN_ID_GLOBAL_STATUS (0x100) - any tool, not gated by a selected
    profile at all (see qt_tester.py's own real
    sendGlobalStatus). A 10s hold before the board falls back to its
    own automatic color scheme - real, but low-stakes if it lapses."""
    night_code = {"standard": 0x00, "night": 0x01, "standby": 0x0F}.get(night_mode)
    if night_code is None:
        raise ValueError("unknown OLED mode")
    # RGB status/ring color is the one deliberate exception to
    # bounded_int()'s own strict rejection - a cosmetic status LED color
    # is explicitly low-stakes (see this function's own header comment
    # on the 10s automatic-fallback hold), never a movement/actuation
    # value, so clamp_for_display() is the right, honest tool here.
    return CAN_ID_GLOBAL_STATUS, bytes([
        clamp_for_display(status_rgb[0], 0, 255), clamp_for_display(status_rgb[1], 0, 255), clamp_for_display(status_rgb[2], 0, 255),
        night_code,
        clamp_for_display(ring_rgb[0], 0, 255), clamp_for_display(ring_rgb[1], 0, 255), clamp_for_display(ring_rgb[2], 0, 255),
        0x01 if ring_on else 0x00,
    ])


def spi_passthrough_frame(hex_bytes: str) -> tuple[int, bytes]:
    """CAN_ID_EXP_SPI_CMD (0x180) - CONN_EXPANSION's generic, non-TMC5160-
    aware bit-banged SPI passthrough (see qt_tester.py's own
    real sendExpansionSpi). 1-7 real raw bytes, never guessed from a
    malformed hex string."""
    try:
        if not plain_text_number(hex_bytes):
            raise ValueError(hex_bytes)
        tx = bytes(int(b, 16) for b in hex_bytes.split())
    except ValueError as exc:
        raise ValueError("not valid space-separated hex bytes, e.g. 01 02 03") from exc
    if not 1 <= len(tx) <= 7:
        raise ValueError("must be 1 to 7 bytes")
    return 0x180, bytes([len(tx)]) + tx


def decode_spi_response(data: bytes) -> bytes | None:
    """Decodes CAN_ID_EXP_SPI_RESP (0x181) - a length-prefixed byte
    string. None on a malformed/truncated response, never a guessed
    partial read."""
    if not data:
        return None
    n = data[0]
    rx = data[1:1 + n]
    if len(rx) < n:
        return None
    return rx


def decode_diag0(data: bytes) -> bool | None:
    """Decodes CAN_ID_DIAG0_RESP (0x183) - the diode-ORed TMC_DIAG0
    stall/fault line, real high/low, never a guessed default."""
    if len(data) < 1:
        return None
    return bool(data[0])


def decode_fram_state(data: bytes) -> dict[str, object] | None:
    """Decodes CAN_ID_FRAM_STATE_RESP (0x191) - the FM24CL64B's own real
    recovered-state record (also what an erase's own response carries,
    now genuinely empty). `valid=False` is a real, meaningful state
    (nothing was ever saved) distinct from `None` (no response at all)."""
    if len(data) < 8:
        return None
    valid, tool_id, had_error, temp_hi, temp_lo, speed, dir_or_interlock, fan = data[:8]
    return {
        "valid": bool(valid),
        "tool_id": tool_id,
        "had_error": bool(had_error),
        "temp": (temp_hi << 8) | temp_lo,
        "speed": speed,
        "dir_or_interlock": bool(dir_or_interlock),
        "fan": fan,
    }


def decode_expansion_board_type(data: bytes) -> str | None:
    """Decodes CAN_ID_EXPANSION_TYPE_RESP (0x1A1) - real, read-only (the
    Flasher is the only tool that ever writes this). Out-of-range and
    too-short responses are both real "no answer" conditions from an
    older firmware that predates this register, not a value to guess."""
    if len(data) < 1 or data[0] >= len(EXPANSION_BOARD_TYPES):
        return None
    return EXPANSION_BOARD_TYPES[data[0]]


def decode_mlx_sensor_variant(data: bytes) -> str | None:
    """Decodes CAN_ID_MLX_VARIANT_RESP (0x1A7) - same real read-only
    reasoning as decode_expansion_board_type above."""
    if len(data) < 1 or data[0] >= len(MLX_SENSOR_VARIANTS):
        return None
    return MLX_SENSOR_VARIANTS[data[0]]


def decode_free_tool_config(data: bytes) -> dict[str, object] | None:
    """Decodes CAN_ID_FREE_TOOL_CONFIG_RESP (0x1A3) - the real raw
    ID-jumper reading plus what it resolves to (0 = none
    selected, 1 to 25 = a tool), read-only here (only the Flasher ever writes it)."""
    if len(data) < 2:
        return None
    raw_id_pin, selection = data[0], data[1]
    # 0 = none selected, 1..25 = one of the tools (firmware_can_global_pre.c accepts up to 25); it used to stop at 12, from the time there were 12 profiles
    tool_name = TOOL_NAMES.get(selection - 1) if 1 <= selection <= len(TOOL_NAMES) else None
    return {"raw_id_pin": raw_id_pin, "selection": selection, "tool_name": tool_name}


def decode_peripheral_info(data: bytes) -> dict[str, object] | None:
    """Decodes CAN_ID_PERIPHERAL_INFO_RESP (0x1A5) - real peripheral type
    + device serial (lets multiple otherwise-identical boards be told
    apart on the same bus), read-only here (only the Flasher ever writes
    the serial; the type is a fixed constant, never writable)."""
    if len(data) < 2:
        return None
    return {"peripheral_type": data[0], "serial": data[1], "is_urtc": data[0] == 0x03}


def decode_feeder_position(data: bytes) -> int | None:
    """Decodes CAN_ID_SOLDER_FEEDER_POS (0x132): the wire feeder's open-loop position in signed steps (big-endian
    32 bits). Open loop: the motor has no encoder, so this is the board's own estimate from commanded steps."""
    if len(data) < 4:
        return None
    return int.from_bytes(data[0:4], "big", signed=True)


def decode_vacuum_frame(data: bytes) -> dict[str, int | bool] | None:
    """Real decoder for CAN_ID_VACUUM_TELEMETRY (0x145) - the one real
    shape both qt_tester.py's live watch and this module's own test
    fixture below decode, so there is exactly one place that shape is
    ever written down. Returns None on a too-short frame rather than
    raising - a malformed/truncated frame on the wire is a real
    condition a live watch must just skip, not a hard error."""
    if len(data) < 3:
        return None
    return {"adc": struct.unpack(">H", data[:2])[0], "detected": bool(data[2])}


def is_scan_probe_impact(data: bytes) -> bool:
    """Real decoder for CAN_ID_IMPACT_EVENT (0x095) - true only for the
    documented "contact" byte (0x01); any other/empty payload on the same
    ID is real bus traffic that isn't an actual impact and must not be
    counted as one."""
    return len(data) >= 1 and data[0] == 0x01


def decode_telemetry_fixture(can_id: int, data: bytes) -> dict[str, int | bool]:
    """Decode only documented telemetry shapes for test fixtures.

    This has no UI or transport path, so a test cannot accidentally make
    simulated values appear as a real device reading.
    """
    if can_id == CAN_ID_VACUUM_TELEMETRY:
        decoded = decode_vacuum_frame(data)
        if decoded is not None:
            return decoded
    if can_id == CAN_ID_DRILL_TELEMETRY and len(data) >= 3:
        return {"rpm": struct.unpack(">H", data[:2])[0], "endstop": bool(data[2])}
    if can_id in {CAN_ID_AOI_TELEMETRY, CAN_ID_LASER_TELEMETRY} and data:
        return {"endstop": bool(data[0])}
    if can_id in {CAN_ID_3DP_HOTEND_TELEM, CAN_ID_3DP_LAYER_FAN_RPM, CAN_ID_3DP_HOTEND_FAN_RPM} and len(data) >= 2:
        return {"value": struct.unpack(">H", data[:2])[0]}
    raise ValueError("unsupported or malformed telemetry fixture")


# --- URTC firmware 0.3.2+: thermal runaway guard and reset cause --------
# 0x111 byte 4 is the thermal runaway guard's fault code and byte 5 the RCC
# reset cause latched at boot; older firmware answers only 4 bytes, so a
# missing byte means "not reported", never 0 (URTC docs/CANBUS.TXT).
THERMAL_FAULT_NAMES = {
    1: "MAXTEMP",
    2: "HEATING_NO_RISE",
    3: "DROPPED_AT_TARGET",
}
RESET_CAUSE_BITS = (
    (0x01, "IWDG"), (0x02, "WWDG"), (0x04, "SOFTWARE"), (0x08, "POWER_ON"),
    (0x10, "PIN"), (0x20, "LOW_POWER"), (0x40, "OPTION_BYTES"),
)


ERROR_REASON_NAMES = {
    1: "UNKNOWN", 2: "THERMAL", 3: "SENSOR", 4: "TOOL_ID", 5: "COMMS_WATCHDOG", 6: "FAN_STALL", 7: "STEPPER_SILENCE", 8: "MAGNET_RELEASE", 9: "ESTOP", 10: "ESTOP_SILENCE",
}
CLEAR_RESULT_NAMES = {
    1: "CLEARED", 2: "REFUSED_SWITCH_OFF", 3: "REFUSED_NO_ERROR", 4: "REFUSED_NOT_CLEARABLE", 5: "REFUSED_HOT", 6: "REFUSED_ACTUATOR_ON",
}


def decode_quick_state(data: bytes) -> dict[str, object] | None:
    """Decodes CAN_ID_ACTIVE_TOOL_RESP (0x111), including the optional
    thermal fault code (byte 4), reset cause (byte 5), the reason of the
    latched error (byte 6) and the outcome of the last clear-error command
    (byte 7); a byte the firmware does not send is None, not zero."""
    if len(data) < 4:
        return None
    thermal = data[4] if len(data) >= 5 else None
    reset = data[5] if len(data) >= 6 else None
    reason = data[6] if len(data) >= 7 else None
    clear = data[7] if len(data) >= 8 else None
    return {
        "tool_id": data[0],
        "system_error": bool(data[1]),
        "can_error": bool(data[2]),
        "booting": bool(data[3]),
        "thermal_fault": thermal,
        "thermal_fault_name": THERMAL_FAULT_NAMES.get(thermal, f"CODE_{thermal}") if thermal else None,
        "reset_cause": reset,
        "reset_causes": [name for bit, name in RESET_CAUSE_BITS if reset is not None and reset & bit],
        "watchdog_reset": bool(reset is not None and reset & 0x01),
        "error_reason": reason,
        "error_reason_name": ERROR_REASON_NAMES.get(reason, f"CODE_{reason}") if reason else None,
        "clear_result": clear,
        "clear_result_name": CLEAR_RESULT_NAMES.get(clear, f"CODE_{clear}") if clear else None,
    }


def decode_thermal_stats(data: bytes) -> dict[str, object] | None:
    """Decodes CAN_ID_THERMAL_STATS_RESP (0x1AB): lifetime thermal fault
    count, total heater-on seconds, last fault code, and whether the
    counters live in F-RAM (False = F-RAM missing, RAM-only since boot)."""
    if len(data) < 8:
        return None
    last = data[6]
    return {
        "fault_count": (data[0] << 8) | data[1],
        "heater_on_seconds": (data[2] << 24) | (data[3] << 16) | (data[4] << 8) | data[5],
        "last_fault": last,
        "last_fault_name": THERMAL_FAULT_NAMES.get(last, f"CODE_{last}") if last else None,
        "persisted": bool(data[7]),
    }


def evaluate_thermal_runaway_bench_test(before: dict | None, after: dict | None,
                                        quick: dict | None) -> tuple[bool, list[str]]:
    """Verdict for the thermal runaway bench test (docs/THERMAL_RUNAWAY_BENCH_TEST.md):
    `before`/`after` are decode_thermal_stats() results taken before and
    after provoking the fault, `quick` a decode_quick_state() taken after.
    Passes only when the board latched a critical error, reported a
    thermal fault code in 0x111, and counted exactly that fault."""
    reasons: list[str] = []
    if before is None or after is None:
        reasons.append("no 0x1AB answer - the board needs URTC firmware 0.3.3 or newer")
    if quick is None:
        reasons.append("no 0x111 answer after the fault")
    if reasons or before is None or after is None or quick is None:
        return False, reasons
    if not quick["system_error"]:
        reasons.append("0x111 byte 1: no critical error latched - the heater was NOT cut")
    if not quick["thermal_fault"]:
        reasons.append("0x111 byte 4: no thermal fault code reported")
    if after["fault_count"] != before["fault_count"] + 1 and after["fault_count"] != 0xFFFF:
        reasons.append(f"thermal fault counter went {before['fault_count']} -> {after['fault_count']}, expected +1")
    if quick["thermal_fault"] and after["last_fault"] != quick["thermal_fault"]:
        reasons.append("0x1AB last fault code does not match 0x111 byte 4")
    return not reasons, reasons



# --- Thermal image geometry and chunk assembly ---------------------------
# 0x1A7 byte 0 is the sensor variant. The MLX90641 is 16x12 (12 chunks of 16 pixels); the MLX90640/90642 are 32x24 (48 chunks). A chunk is 4 frames of 8 bytes: 16
# signed 16-bit centi-degree values.
THERMAL_CHUNK_PIXELS = 16
THERMAL_CHUNK_FRAMES = 4
THERMAL_STATUS_READY = 0x02
_THERMAL_GRIDS = {1: (32, 24), 2: (16, 12), 3: (32, 24)}


def thermal_grid(variant: int | None) -> tuple[int, int, int] | None:
    """(width, height, chunk count) for a 0x1A7 sensor variant, or None when no sensor is configured or the variant is unknown."""
    if variant not in _THERMAL_GRIDS:
        return None
    width, height = _THERMAL_GRIDS[variant]
    return width, height, width * height // THERMAL_CHUNK_PIXELS


def decode_thermal_chunk(frames: list[bytes]) -> list[int] | None:
    """The 16 centi-degree values of one chunk from its 4 frames, or None if the chunk is not complete."""
    if len(frames) != THERMAL_CHUNK_FRAMES or any(len(frame) != 8 for frame in frames):
        return None
    raw = b"".join(frames)
    return [struct.unpack(">h", raw[i * 2:i * 2 + 2])[0] for i in range(THERMAL_CHUNK_PIXELS)]


def thermal_pixels(chunks: dict[int, list[int]], chunk_count: int) -> list[int | None]:
    """All the pixels of an image in position order. A chunk that was lost leaves 16 None, so the pixels after it keep their place instead of sliding."""
    pixels: list[int | None] = []
    for index in range(chunk_count):
        pixels.extend(chunks.get(index) or [None] * THERMAL_CHUNK_PIXELS)
    return pixels


# --- Board health while connected -----------------------------------------
class BusHealthTracker:
    """Judges the periodic 0x111 answers. A board that stops answering (broken cable, reset, bus-off) is the worst fault, so consecutive silences count as one; the
    critical-error (byte 1), CAN-error (byte 2) and thermal-fault (byte 4) bytes count too."""

    NO_RESPONSE_LIMIT = 2

    def __init__(self) -> None:
        self._misses = 0

    def evaluate(self, tool_data: bytes | None) -> list[tuple[str, dict]] | None:
        """The problems seen as (translation key, arguments), an empty list when healthy, or None when there is no verdict yet (one silent poll)."""
        if tool_data is None:
            self._misses += 1
            if self._misses >= self.NO_RESPONSE_LIMIT:
                return [("STATE_BOARD_NOT_RESPONDING", {})]
            return None
        self._misses = 0
        problems: list[tuple[str, dict]] = []
        if len(tool_data) >= 2 and tool_data[1]:
            problems.append(("STATE_CRITICAL_ERROR", {}))
        if len(tool_data) >= 3 and tool_data[2]:
            problems.append(("STATE_CAN_BUS_ERROR", {}))
        if len(tool_data) >= 5 and tool_data[4]:
            fault = THERMAL_FAULT_NAMES.get(tool_data[4], f"CODE_{tool_data[4]}")
            problems.append(("STATE_THERMAL_FAULT", {"fault": fault}))
        return problems


BUS_SYMPTOM_KEYS = {
    "rates_declared_differ": "STATE_RATES_DECLARED_DIFFER",
    "mixed_bus_suspected": "STATE_MIXED_BUS_SUSPECTED",
    "no_head_at_any_speed": "STATE_NO_HEAD_AT_ANY_SPEED",
    "bus_errors": "STATE_BUS_ERRORS",
    "legacy_head_known": "STATE_LEGACY_HEAD_KNOWN",
}


def bus_symptoms(profile_frames, found_nobody_at_any_speed: bool = False, heads_on_bus=(), thresholds=None, info_frames=()) -> list[tuple[str, dict]]:
    """The warnings about the bus that its symptoms give, as (translation key, arguments) like BusHealthTracker.evaluate: the health frames (0x1B8) of the heads that were
    heard, a search that found nobody at any speed and the heads known to be built for 500 kbit/s. ``info_frames`` are the identity frames (0x1BB): heads of protocol version 2
    declare the speed of their bus there, and two different declared speeds are a mixed bus for certain. A head at another speed than the bus cannot be heard, so the symptoms
    stay the way to notice a head that declares nothing."""
    from urtc_can import bus_health, health_info
    profiles = [fields for fields in (protocol.decode_health_profile(bytes(frame)) for frame in profile_frames) if fields]
    declared = health_info.declared_rates(bytes(frame) for frame in info_frames)
    return [(BUS_SYMPTOM_KEYS[code], {}) for code in bus_health.warnings(profiles, found_nobody_at_any_speed, heads_on_bus, thresholds, declared)]


def declared_rate_line(info_frames) -> tuple[str, dict] | None:
    """The (translation key, arguments) that say the bus speed the heads declare in their identity frames (0x1BB), or None when no identity frame was heard. Two different
    declared speeds are shown as the speeds one after the other; a head of older firmware that declares nothing gives the line for not declared."""
    from urtc_can import health_info
    frames = [bytes(frame) for frame in info_frames]
    if not any(health_info.parse(frame) is not None for frame in frames):
        return None
    rates = sorted(set(health_info.declared_rates(frames)), reverse=True)
    if not rates:
        return ("STATE_RATE_NOT_DECLARED", {})
    return ("STATE_RATE_DECLARED", {"rate": " / ".join(health_info.rate_text(rate) for rate in rates)})


def firmware_version_text(major: int, minor: int, patch_frame: bytes | None) -> str:
    """The firmware version as the board reported it. 0x7F9 carries only major and minor; firmware from 0.3.5 on adds the
    patch in the companion frame 0x7E9 right after it. Without that frame, or with the patch marked unknown (0xFF), the patch is not
    guessed: the text stays "major.minor"."""
    fields = protocol.decode_version_patch_response(patch_frame) if patch_frame else None
    patch = fields["patch"] if fields else None
    if patch is None or patch == protocol.PATCH_UNKNOWN:
        return f"{major}.{minor}"
    return f"{major}.{minor}.{patch}"
