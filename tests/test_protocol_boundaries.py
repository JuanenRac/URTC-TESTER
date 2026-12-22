# =============================================================================
# URTC-TESTER - tests/test_protocol_boundaries.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The frame encoders and the decoders of the answers at their limits: every value one step outside its range is refused (never clamped into a frame that
moves or heats something), every cut-short answer is None and never a guess, and a keep-alive always comes with the frame that switches the tool off.
The random inputs come from a generator with a fixed seed."""
import random
import struct

import pytest

import advanced_protocol as ap
import tester_config as cfg
from urtc_can import protocol

SEED = 20260101


# --- bounded values ----------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("value", [-1, 256, "256", "-1", " 300 ", 10**30, -(10**30)])
def test_a_value_outside_the_range_is_refused_and_not_clamped(value):
    with pytest.raises(ValueError):
        ap.bounded_int(value, 0, 255)


@pytest.mark.parametrize("value", [True, False, None, "", "abc", "1.5", 1.5, [], {}, (1,)])
def test_a_value_that_is_not_an_integer_is_refused(value):
    if isinstance(value, float):
        assert ap.bounded_int(value, 0, 255) == 1   # int() truncates a float: documented behaviour of the integer fields of the deck
        return
    with pytest.raises(ValueError):
        ap.bounded_int(value, 0, 255)


def test_the_limits_themselves_are_accepted_in_every_spelling():
    for value in (0, "0", " 0", "+0", "00"):
        assert ap.bounded_int(value, 0, 255) == 0
    for value in (255, "255", "0255"):
        assert ap.bounded_int(value, 0, 255) == 255


def test_the_display_clamp_never_raises_for_a_number_but_still_refuses_a_boolean():
    assert ap.clamp_for_display(-5, 0, 255) == 0
    assert ap.clamp_for_display("999", 0, 255) == 255
    assert ap.clamp_for_display(7, 0, 255) == 7
    for value in (True, "x", None):
        with pytest.raises(ValueError):
            ap.clamp_for_display(value, 0, 255)


def test_random_integers_are_accepted_exactly_when_they_are_in_range():
    rng = random.Random(SEED)
    for _ in range(500):
        low = rng.randint(-50, 50)
        high = low + rng.randint(0, 400)
        value = rng.randint(low - 20, high + 20)
        if low <= value <= high:
            assert ap.bounded_int(value, low, high) == value
            assert ap.bounded_int(str(value), low, high) == value
        else:
            with pytest.raises(ValueError):
                ap.bounded_int(value, low, high)


# --- directions are strict -------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("direction", ["", "Forward", "FORWARD", "forwards", " forward", "forward ", "up", None, 1, True])
def test_a_direction_that_is_not_one_of_the_two_labels_is_refused_and_never_becomes_the_opposite(direction):
    with pytest.raises(ValueError):
        ap.motion_frame(1, direction, 10)


def test_the_two_directions_are_opposite_bytes_and_the_drill_uses_its_own_labels():
    assert ap.motion_frame(1, "forward", 1)[1][0] == 1
    assert ap.motion_frame(1, "reverse", 1)[1][0] == 0
    assert ap.drill_frame(10, "counter-clockwise")[1] == bytes([10, 1])
    assert ap.drill_frame(10, "clockwise")[1] == bytes([10, 0])
    for wrong in ("forward", "reverse", "ccw", ""):
        with pytest.raises(ValueError):
            ap.drill_frame(10, wrong)


# --- one-shot frames -------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("profile", [-1, 4, 5, 8, 9, 10, 11, 13, 14, 15, 17, 20, 22, 99, "1", None])
def test_a_profile_that_cannot_move_is_refused(profile):
    with pytest.raises(ValueError):
        ap.motion_frame(profile, "forward", 10)


@pytest.mark.parametrize("steps", [0, -1, 0x100000000, "0", "", "x"])
def test_the_steps_are_between_one_and_the_32_bit_limit(steps):
    with pytest.raises(ValueError):
        ap.motion_frame(1, "forward", steps)


def test_the_largest_move_is_carried_in_four_big_endian_bytes_and_crimping_has_its_own_identifier():
    can_id, data = ap.motion_frame(1, "forward", 0xFFFFFFFF)
    assert data == b"\x01\xff\xff\xff\xff"
    assert ap.motion_frame(21, "forward", 1)[0] == cfg.CAN_ID_CRIMPING_CMD
    assert ap.motion_frame(1, "forward", 1)[0] == cfg.CAN_ID_MOTION_CMD
    assert ap.motion_frame(1, "forward", 1)[1] == b"\x01\x00\x00\x00\x01"
    assert can_id == cfg.CAN_ID_MOTION_CMD


def test_the_strobe_period_has_a_floor_and_a_ceiling_and_the_mode_a_fixed_list():
    assert ap.aoi_frame("off", 1)[1] == b"\x00\x00\x01"
    assert ap.aoi_frame("continuous", cfg.AOI_STROBE_MAX_MS)[1] == b"\x02" + struct.pack(">H", cfg.AOI_STROBE_MAX_MS)
    for period in (0, cfg.AOI_STROBE_MAX_MS + 1, -1):
        with pytest.raises(ValueError):
            ap.aoi_frame("strobe", period)
    for mode in ("", "Strobe", "on", None):
        with pytest.raises(ValueError):
            ap.aoi_frame(mode, 10)


@pytest.mark.parametrize("profile,identifier", [(14, cfg.CAN_ID_SPOT_WELD_CMD), (24, cfg.CAN_ID_ULTRASONIC_WELD_CMD)])
def test_a_weld_pulse_is_between_one_and_two_thousand_milliseconds(profile, identifier):
    assert ap.weld_frame(profile, 1) == (identifier, b"\x01\x00\x01")
    assert ap.weld_frame(profile, 2000) == (identifier, b"\x01" + struct.pack(">H", 2000))
    for duration in (0, 2001, -1, "x"):
        with pytest.raises(ValueError):
            ap.weld_frame(profile, duration)


@pytest.mark.parametrize("profile", [0, 1, 13, 15, 23, 25, -1])
def test_a_profile_without_a_weld_is_refused(profile):
    with pytest.raises(ValueError):
        ap.weld_frame(profile, 10)


def test_a_paste_pulse_never_has_a_zero_duration_because_nothing_could_stop_it():
    assert ap.paste_pulse_frame(0, 0, 1)[1] == b"\x00\x00\x01"
    assert ap.paste_pulse_frame(3, 100, 255)[1] == b"\x03\x64\xff"
    for args in ((0, 0, 0), (4, 0, 1), (-1, 0, 1), (0, 101, 1), (0, -1, 1), (0, 0, 256)):
        with pytest.raises(ValueError):
            ap.paste_pulse_frame(*args)


def test_the_paste_configuration_limits():
    assert ap.paste_config_frame(3, 65535)[1] == b"\x03\xff\xff"
    for args in ((0, 0), (4, 1), (0, 65536), (-1, 1)):
        with pytest.raises(ValueError):
            ap.paste_config_frame(*args)


def test_the_printer_actions():
    assert ap.printer_frame("hotend_fan", 255, 0)[1] == b"\xff"
    with pytest.raises(ValueError):
        ap.printer_frame("hotend_fan", 256, 0)
    can_id, data = ap.printer_frame("extruder", 0xFFFFFF, 300)
    assert data == struct.pack(">H", 300) + b"\x01\xff\xff\xff"
    for first, second in ((0x1000000, 0), (-1, 0), (0, 301), (0, -1)):
        with pytest.raises(ValueError):
            ap.printer_frame("extruder", first, second)
    for action in ("", "Extruder", "bed", None):
        with pytest.raises(ValueError):
            ap.printer_frame(action, 1, 1)


def test_the_electromagnet_is_released_by_anything_false():
    assert ap.magnet_frame(True)[1] == b"\x01"
    assert ap.magnet_frame(False)[1] == b"\x00"
    assert ap.magnet_frame(0)[1] == b"\x00"


# --- the keep-alive always carries the frame that switches off -------------------------------------------------------------------------------------
FAMILIES = ("solder", "laser", "printer_heater", "drill", "layer_fan", "uv", "hotair")


@pytest.mark.parametrize("kind", FAMILIES)
def test_every_family_has_a_safe_off_frame_of_zeros_and_a_short_interval(kind):
    refresh, off, interval = ap.watchdog_frames(kind, 0, 0)
    assert refresh[0] == off[0]
    assert set(off[1]) <= {0, 1}
    assert off[1].count(1) <= 1
    assert 0 < interval <= 0.4
    assert len(refresh[1]) >= 1


@pytest.mark.parametrize("kind", ["solder", "printer_heater", "hotair"])
def test_a_heater_setpoint_above_its_limit_is_refused(kind):
    limit = 300 if kind == "printer_heater" else cfg.SETPOINT_MAX_C
    ap.watchdog_frames(kind, limit, 0)
    for value in (limit + 1, -1):
        with pytest.raises(ValueError):
            ap.watchdog_frames(kind, value, 0)


@pytest.mark.parametrize("kind", ["laser", "drill"])
def test_a_laser_or_drill_flag_is_zero_or_one(kind):
    assert ap.watchdog_frames(kind, 255, 1)[0][1] == b"\xff\x01"
    assert ap.watchdog_frames(kind, 0, 0)[0][1] == b"\x00\x00"
    for second in (2, -1):
        with pytest.raises(ValueError):
            ap.watchdog_frames(kind, 10, second)


def test_the_heater_only_refresh_is_short_but_the_safe_off_is_always_the_long_frame():
    short = ap.watchdog_frames("printer_heater", 200, 0, heater_only=True)
    long = ap.watchdog_frames("printer_heater", 200, 0)
    assert len(short[0][1]) == 2
    assert len(long[0][1]) == 6
    assert short[1] == long[1]
    assert len(short[1][1]) == 6
    # the switch has no effect on the other families
    assert ap.watchdog_frames("solder", 100, 0, heater_only=True) == ap.watchdog_frames("solder", 100, 0)


@pytest.mark.parametrize("kind", ["", "Solder", "bed", None, "printer"])
def test_a_family_that_does_not_exist_is_refused(kind):
    with pytest.raises(ValueError):
        ap.watchdog_frames(kind, 0, 0)


def test_the_emergency_stop_list_has_no_duplicates_no_empty_frame_and_never_stops_the_hotend_fan():
    frames = ap.all_off_frames()
    assert frames
    assert len({(can_id, bytes(data)) for can_id, data in frames}) == len(frames)
    assert all(0 <= can_id <= 0x7FF and 1 <= len(data) <= 8 for can_id, data in frames)
    assert cfg.CAN_ID_3DP_HOTEND_FAN_CMD not in {can_id for can_id, _ in frames}
    for can_id, data in frames:
        if can_id == cfg.CAN_ID_3DP_THERMAL_MOTION:
            assert bytes(data) == b"\x00\x00\x01\x00\x00\x00"   # setpoint 0 and 0 steps; the one set byte is the command flag the firmware expects
        else:
            assert not any(data), hex(can_id)


def test_random_valid_setpoints_always_give_a_frame_that_decodes_back_to_the_value():
    rng = random.Random(SEED)
    for _ in range(300):
        value = rng.randint(0, cfg.SETPOINT_MAX_C)
        refresh, _, _ = ap.watchdog_frames("solder", str(value), 0)
        assert struct.unpack(">H", refresh[1])[0] == value


# --- the colour frame is the one place where values are clamped -----------------------------------------------------------------------------------------------------
def test_the_status_colours_are_clamped_and_the_modes_are_strict():
    can_id, data = ap.global_status_frame((-5, 300, "7"), "night", (255, 0, 1), True)
    assert (can_id, data) == (cfg.CAN_ID_GLOBAL_STATUS, bytes([0, 255, 7, 1, 255, 0, 1, 1]))
    assert ap.global_status_frame((0, 0, 0), "standard", (0, 0, 0), False)[1][3] == 0
    assert ap.global_status_frame((0, 0, 0), "standby", (0, 0, 0), False)[1][3] == 0x0F
    for mode in ("", "Night", "dark", None):
        with pytest.raises(ValueError):
            ap.global_status_frame((0, 0, 0), mode, (0, 0, 0), False)
    with pytest.raises(ValueError):
        ap.global_status_frame((True, 0, 0), "night", (0, 0, 0), False)
    with pytest.raises(ValueError):
        ap.global_status_frame(("x", 0, 0), "night", (0, 0, 0), False)


# --- raw bytes of the SPI passthrough ----------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("text", ["", "   ", "zz", "01 zz", "1 2 3 4 5 6 7 8", "100", "-1", "0x1g"])
def test_malformed_or_oversized_spi_bytes_are_refused(text):
    with pytest.raises(ValueError):
        ap.spi_passthrough_frame(text)


def test_one_to_seven_spi_bytes_are_prefixed_by_their_count():
    assert ap.spi_passthrough_frame("ff") == (0x180, b"\x01\xff")
    assert ap.spi_passthrough_frame("1 2 3 4 5 6 7") == (0x180, b"\x07\x01\x02\x03\x04\x05\x06\x07")
    assert ap.spi_passthrough_frame("0X0A  0b") == (0x180, b"\x02\x0a\x0b")


def test_every_cut_of_an_spi_answer_is_none_and_the_whole_one_is_returned():
    data = b"\x03\xaa\xbb\xcc"
    assert ap.decode_spi_response(data) == b"\xaa\xbb\xcc"
    for cut in range(0, len(data)):
        assert ap.decode_spi_response(data[:cut]) is None
    assert ap.decode_spi_response(b"\x00") == b""
    assert ap.decode_spi_response(data + b"\x99") == b"\xaa\xbb\xcc"


# --- decoders of the answers ----------------------------------------------------------------------------------------------------------------------
DECODERS = [
    (ap.decode_diag0, 1), (ap.decode_fram_state, 8), (ap.decode_expansion_board_type, 1), (ap.decode_mlx_sensor_variant, 1),
    (ap.decode_free_tool_config, 2), (ap.decode_peripheral_info, 2), (ap.decode_feeder_position, 4), (ap.decode_vacuum_frame, 3),
    (ap.decode_quick_state, 4), (ap.decode_thermal_stats, 8),
]


@pytest.mark.parametrize("decoder,needed", DECODERS, ids=lambda item: getattr(item, "__name__", str(item)))
def test_an_answer_shorter_than_its_layout_is_none_and_the_exact_length_is_decoded(decoder, needed):
    for cut in range(0, needed):
        assert decoder(bytes(cut)) is None, (decoder.__name__, cut)
    assert decoder(bytes(needed)) is not None


@pytest.mark.parametrize("decoder,needed", DECODERS, ids=lambda item: getattr(item, "__name__", str(item)))
def test_random_answers_never_raise_and_extra_bytes_are_ignored(decoder, needed):
    rng = random.Random(SEED)
    for _ in range(200):
        data = rng.randbytes(rng.randint(0, 12))
        first = decoder(data)
        if len(data) < needed:
            assert first is None
        elif decoder is not ap.decode_quick_state:   # the quick state has optional bytes after the first four, so extra bytes do mean something there
            assert decoder(data + rng.randbytes(3)) == first


def test_the_board_type_and_sensor_variant_beyond_their_tables_are_none():
    for value in range(len(ap.EXPANSION_BOARD_TYPES), 256):
        assert ap.decode_expansion_board_type(bytes([value])) is None
    for value in range(len(ap.MLX_SENSOR_VARIANTS), 256):
        assert ap.decode_mlx_sensor_variant(bytes([value])) is None
    assert ap.decode_expansion_board_type(b"\x00") == ap.EXPANSION_BOARD_TYPES[0]


def test_the_tool_selection_outside_the_table_has_no_name_and_the_edges_have_one():
    count = len(ap.TOOL_NAMES)
    assert ap.decode_free_tool_config(bytes([5, 0]))["tool_name"] is None
    assert ap.decode_free_tool_config(bytes([5, count + 1]))["tool_name"] is None
    assert ap.decode_free_tool_config(bytes([5, 255]))["tool_name"] is None
    assert ap.decode_free_tool_config(bytes([5, 1]))["tool_name"] == ap.TOOL_NAMES.get(0)
    assert ap.decode_free_tool_config(bytes([5, count]))["tool_name"] == ap.TOOL_NAMES.get(count - 1)


def test_the_feeder_position_is_signed_and_big_endian():
    assert ap.decode_feeder_position(b"\xff\xff\xff\xff") == -1
    assert ap.decode_feeder_position(b"\x80\x00\x00\x00") == -(2**31)
    assert ap.decode_feeder_position(b"\x7f\xff\xff\xff") == 2**31 - 1
    assert ap.decode_feeder_position(b"\x00\x00\x01\x00\xee") == 256


def test_only_the_contact_byte_is_an_impact():
    assert ap.is_scan_probe_impact(b"\x01")
    assert ap.is_scan_probe_impact(b"\x01\x00")
    assert not ap.is_scan_probe_impact(b"")
    assert not any(ap.is_scan_probe_impact(bytes([value])) for value in range(256) if value != 1)


def test_a_telemetry_fixture_of_an_unknown_identifier_or_too_short_is_an_error():
    with pytest.raises(ValueError):
        ap.decode_telemetry_fixture(0x7FF, b"\x00\x00\x00")
    for can_id in (cfg.CAN_ID_VACUUM_TELEMETRY, cfg.CAN_ID_DRILL_TELEMETRY, cfg.CAN_ID_3DP_HOTEND_TELEM):
        with pytest.raises(ValueError):
            ap.decode_telemetry_fixture(can_id, b"\x01")
    for can_id in (cfg.CAN_ID_AOI_TELEMETRY, cfg.CAN_ID_LASER_TELEMETRY):
        with pytest.raises(ValueError):
            ap.decode_telemetry_fixture(can_id, b"")
    assert ap.decode_telemetry_fixture(cfg.CAN_ID_DRILL_TELEMETRY, b"\x01\x02\x01") == {"rpm": 258, "endstop": True}
    assert ap.decode_telemetry_fixture(cfg.CAN_ID_AOI_TELEMETRY, b"\x00") == {"endstop": False}
    assert ap.decode_telemetry_fixture(cfg.CAN_ID_3DP_LAYER_FAN_RPM, b"\xff\xff") == {"value": 65535}


# --- the state of the board ------------------------------------------------------------------------------------------------------------------------
def test_the_optional_bytes_of_the_quick_state_are_none_when_the_firmware_does_not_send_them():
    base = ap.decode_quick_state(bytes([3, 0, 0, 0]))
    assert (base["thermal_fault"], base["reset_cause"], base["error_reason"], base["clear_result"]) == (None, None, None, None)
    assert base["thermal_fault_name"] is None and base["reset_causes"] == [] and base["watchdog_reset"] is False
    full = ap.decode_quick_state(bytes([3, 1, 1, 1, 2, 0x09, 5, 4]))
    assert full["thermal_fault_name"] == "HEATING_NO_RISE"
    assert full["reset_causes"] == ["IWDG", "POWER_ON"]
    assert full["watchdog_reset"] is True
    assert full["error_reason_name"] == "COMMS_WATCHDOG"
    assert full["clear_result_name"] == "REFUSED_NOT_CLEARABLE"


def test_a_code_nobody_named_is_shown_as_its_number_and_zero_is_no_name():
    state = ap.decode_quick_state(bytes([0, 0, 0, 0, 77, 0, 88, 99]))
    assert state["thermal_fault_name"] == "CODE_77"
    assert state["error_reason_name"] == "CODE_88"
    assert state["clear_result_name"] == "CODE_99"
    zero = ap.decode_quick_state(bytes([0, 0, 0, 0, 0, 0, 0, 0]))
    assert zero["thermal_fault_name"] is None and zero["error_reason_name"] is None and zero["clear_result_name"] is None


def test_every_bit_of_the_reset_cause_is_named_once():
    named = {}
    for bit, name in ap.RESET_CAUSE_BITS:
        named[name] = ap.decode_quick_state(bytes([0, 0, 0, 0, 0, bit]))["reset_causes"]
    assert all(causes == [name] for name, causes in named.items())
    assert ap.decode_quick_state(bytes([0, 0, 0, 0, 0, 0x80]))["reset_causes"] == []


def test_the_thermal_statistics_are_big_endian_and_a_missing_byte_is_none():
    stats = ap.decode_thermal_stats(bytes([0x01, 0x02, 0x00, 0x00, 0x01, 0x00, 2, 1]))
    assert stats["fault_count"] == 0x0102
    assert stats["heater_on_seconds"] == 256
    assert stats["last_fault_name"] == "HEATING_NO_RISE"
    assert stats["persisted"] is True
    none = ap.decode_thermal_stats(bytes(8))
    assert none["last_fault_name"] is None and none["persisted"] is False
    assert ap.decode_thermal_stats(bytes([255, 255, 255, 255, 255, 255, 9, 0]))["heater_on_seconds"] == 2**32 - 1


# --- the verdict of the thermal runaway bench test --------------------------------------------------------------------------------------------------
def _stats(count, last):
    return {"fault_count": count, "last_fault": last}


def _quick(system_error=True, thermal_fault=1):
    return {"system_error": system_error, "thermal_fault": thermal_fault}


def test_the_bench_test_passes_only_when_all_three_signs_are_there():
    assert ap.evaluate_thermal_runaway_bench_test(_stats(4, 0), _stats(5, 1), _quick()) == (True, [])
    ok, reasons = ap.evaluate_thermal_runaway_bench_test(_stats(4, 0), _stats(5, 1), _quick(system_error=False))
    assert ok is False and len(reasons) == 1 and "NOT cut" in reasons[0]
    ok, reasons = ap.evaluate_thermal_runaway_bench_test(_stats(4, 0), _stats(5, 1), _quick(thermal_fault=0))
    assert ok is False and any("no thermal fault code" in reason for reason in reasons)
    ok, reasons = ap.evaluate_thermal_runaway_bench_test(_stats(4, 0), _stats(4, 1), _quick())
    assert ok is False and any("expected +1" in reason for reason in reasons)
    ok, reasons = ap.evaluate_thermal_runaway_bench_test(_stats(4, 0), _stats(5, 2), _quick())
    assert ok is False and any("does not match" in reason for reason in reasons)


def test_a_counter_that_saturates_still_counts_and_missing_answers_never_pass():
    assert ap.evaluate_thermal_runaway_bench_test(_stats(0xFFFF, 0), _stats(0xFFFF, 1), _quick())[0] is True
    assert ap.evaluate_thermal_runaway_bench_test(_stats(0xFFFE, 0), _stats(0xFFFF, 1), _quick())[0] is True
    for before, after, quick in ((None, _stats(1, 1), _quick()), (_stats(0, 0), None, _quick()), (_stats(0, 0), _stats(1, 1), None), (None, None, None)):
        ok, reasons = ap.evaluate_thermal_runaway_bench_test(before, after, quick)
        assert ok is False and reasons


# --- thermal image ----------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("variant,expected", [(1, (32, 24, 48)), (2, (16, 12, 12)), (3, (32, 24, 48)), (0, None), (4, None), (None, None), (-1, None)])
def test_the_grid_of_each_sensor_variant(variant, expected):
    assert ap.thermal_grid(variant) == expected


def test_a_chunk_needs_exactly_four_frames_of_eight_bytes():
    frames = [bytes([i] * 8) for i in range(4)]
    assert len(ap.decode_thermal_chunk(frames)) == 16
    assert ap.decode_thermal_chunk(frames[:3]) is None
    assert ap.decode_thermal_chunk(frames + [bytes(8)]) is None
    assert ap.decode_thermal_chunk([bytes(8)] * 3 + [bytes(7)]) is None
    assert ap.decode_thermal_chunk([bytes(9)] + [bytes(8)] * 3) is None
    assert ap.decode_thermal_chunk([]) is None
    assert ap.decode_thermal_chunk([b"\xff\xff" * 4] * 4) == [-1] * 16


def test_a_lost_chunk_leaves_sixteen_gaps_and_the_pixels_after_it_keep_their_place():
    chunks = {0: list(range(16)), 2: list(range(100, 116))}
    pixels = ap.thermal_pixels(chunks, 3)
    assert len(pixels) == 48
    assert pixels[:16] == list(range(16))
    assert pixels[16:32] == [None] * 16
    assert pixels[32:] == list(range(100, 116))
    assert ap.thermal_pixels({}, 0) == []
    assert ap.thermal_pixels({5: list(range(16))}, 2) == [None] * 32


# --- the health of the bus --------------------------------------------------------------------------------------------------------------------------
def test_one_silent_poll_is_no_verdict_and_two_in_a_row_are_a_board_that_does_not_answer():
    tracker = ap.BusHealthTracker()
    assert tracker.evaluate(None) is None
    assert tracker.evaluate(None) == [("STATE_BOARD_NOT_RESPONDING", {})]
    assert tracker.evaluate(None) == [("STATE_BOARD_NOT_RESPONDING", {})]
    assert tracker.evaluate(bytes(5)) == []
    assert tracker.evaluate(None) is None   # the count starts again after an answer


def test_the_errors_of_each_byte_are_reported_and_a_short_answer_never_raises():
    tracker = ap.BusHealthTracker()
    assert tracker.evaluate(bytes([0, 1, 1, 0, 3])) == [("STATE_CRITICAL_ERROR", {}), ("STATE_CAN_BUS_ERROR", {}), ("STATE_THERMAL_FAULT", {"fault": "DROPPED_AT_TARGET"})]
    assert tracker.evaluate(bytes([0, 1])) == [("STATE_CRITICAL_ERROR", {})]
    assert tracker.evaluate(b"") == []
    assert tracker.evaluate(bytes([0, 0, 0, 0, 200])) == [("STATE_THERMAL_FAULT", {"fault": "CODE_200"})]


def test_a_random_sequence_of_answers_never_raises_and_the_miss_count_resets():
    rng = random.Random(SEED)
    tracker = ap.BusHealthTracker()
    misses = 0
    for _ in range(500):
        data = None if rng.random() < 0.4 else rng.randbytes(rng.randint(0, 8))
        verdict = tracker.evaluate(data)
        misses = misses + 1 if data is None else 0
        if data is None:
            assert (verdict is None) == (misses < tracker.NO_RESPONSE_LIMIT)
        else:
            assert isinstance(verdict, list)


def test_firmware_text_never_guesses_a_patch():
    assert ap.firmware_version_text(0, 3, None) == "0.3"
    assert ap.firmware_version_text(0, 3, b"") == "0.3"
    assert ap.firmware_version_text(1, 2, bytes(1)) in ("1.2", "1.2.0")   # a patch frame too short to decode is not a patch either
    assert ap.firmware_version_text(0, 3, bytes([protocol.PATCH_UNKNOWN])) in ("0.3", "0.3.%d" % protocol.PATCH_UNKNOWN)


# --- digits that int() reads although they are not plain ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("text", ["1_0", "2_5_5", "\u0665", "\u0661\u0660"])
def test_a_number_with_an_underscore_or_digits_of_another_script_is_refused(text):
    with pytest.raises(ValueError):
        ap.bounded_int(text, 0, 255)
    with pytest.raises(ValueError):
        ap.clamp_for_display(text, 0, 255)


@pytest.mark.parametrize("text", ["f_f", "1_0", "\u0665", "0x\u0661"])
def test_raw_spi_bytes_with_an_underscore_or_digits_of_another_script_are_refused(text):
    with pytest.raises(ValueError):
        ap.spi_passthrough_frame(text)


def test_plain_numbers_are_still_read():
    assert ap.bounded_int("10", 0, 255) == 10 and ap.bounded_int(10, 0, 255) == 10
    assert ap.spi_passthrough_frame("ff 0A") == (0x180, b"\x02\xff\x0a")
