# =============================================================================
# URTC Tester - tests/test_trace_export_edges.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The edges of the trace export: what a time stamp may look like, the spacing of the bytes, the empty trace and the lines it writes."""
from __future__ import annotations

import time

import pytest

import tester_trace_export as export


@pytest.mark.parametrize(
    "stamp, seconds",
    [
        ("00:00:00.000", 0.0),
        ("00:00:00.001", 0.001),
        ("00:00:59.999", 59.999),
        ("23:59:59.999", 86399.999),
        ("01:02:03.004", 3723.004),
        ("1:2:3.4", 3723.004),  # short fields are read as numbers, the same as before
    ],
)
def test_a_stamp_in_the_shape_of_the_monitor_is_read(stamp, seconds):
    assert export.parse_ts_to_seconds(stamp) == pytest.approx(seconds)


@pytest.mark.parametrize(
    "stamp",
    [
        "",
        "10:00:00",  # no milliseconds
        "10:00:00.",
        ".250",
        "10:00:00.-250",  # a sign is not a digit: it used to give a time before the second
        "10:00:00.+5",
        "-1:00:00.000",
        "10:-5:00.000",
        "10: 5:00.000",
        "10:00:0_5.000",  # int() reads an underscore as a separator
        "10:00:00.2_5",
        "10:00:00.250\n",  # a final line break
        " 10:00:00.250",
        "10:00:00.250 ",
        "\u0661\u0660:00:00.250",  # Arabic-Indic digits
        "10:00:00.\uff12\uff15\uff10",  # full-width digits
        "10:00:00:250",
        "10.00.00.250",
        "10:00.00.250",
        "10:00:00.250.1",
    ],
)
def test_a_stamp_that_is_not_the_shape_of_the_monitor_is_none(stamp):
    assert export.parse_ts_to_seconds(stamp) is None


@pytest.mark.parametrize("value", [None, 5, 5.5, b"10:00:00.000", ["10:00:00.000"], True])
def test_a_stamp_that_is_not_text_is_none(value):
    assert export.parse_ts_to_seconds(value) is None


def test_the_offsets_start_at_the_first_readable_stamp_not_at_the_first_row():
    rows = [("junk", "1", 0, "", 0), ("10:00:01.000", "1", 0, "", 0), ("10:00:01.500", "1", 0, "", 0), ("bad", "1", 0, "", 0)]
    assert export.offsets_ms(rows) == [0.0, 0.0, 500.0, 30.0]


def test_a_trace_without_one_readable_stamp_is_spaced_by_ten_milliseconds():
    rows = [("a", "1", 0, "", 0), ("-1", "1", 0, "", 0), ("10:00:00.-5", "1", 0, "", 0)]
    assert export.offsets_ms(rows) == [0.0, 10.0, 20.0]


def test_no_rows_give_no_offsets():
    assert export.offsets_ms([]) == []


def test_the_same_stamp_twice_is_a_zero_offset_and_a_stamp_before_the_first_wraps_a_day():
    rows = [("10:00:00.500", "1", 0, "", 0), ("10:00:00.500", "1", 0, "", 0), ("09:59:59.500", "1", 0, "", 0)]
    offsets = export.offsets_ms(rows)
    assert offsets[:2] == [0.0, 0.0]
    assert offsets[2] == pytest.approx((86400.0 - 1.0) * 1000.0)


@pytest.mark.parametrize(
    "given, expected",
    [
        ("", ""),
        (None, ""),
        ("0102FF", "01 02 FF"),
        ("01 02 ff", "01 02 FF"),
        ("  01\t02\n", "01 02"),
        ("abcd", "AB CD"),
        ("012", "012"),  # an odd number of digits is kept as it came
        ("01 0", "01 0"),
        ("0G", "0G"),  # not hexadecimal
        ("0x01", "0x01"),
        ("\u0661\u0662", "\u0661\u0662"),  # digits of another script are not hexadecimal
        ("  zz ", "zz"),  # kept, with the blanks at the ends removed
    ],
)
def test_the_bytes_are_spaced_in_pairs_in_upper_case_or_kept_as_they_came(given, expected):
    assert export.spaced_bytes(given) == expected


def test_a_full_frame_of_eight_bytes_is_spaced():
    assert export.spaced_bytes("0011223344556677") == "00 11 22 33 44 55 66 77"


def test_an_empty_trace_has_only_its_header_and_ends_with_one_line_break():
    trc = export.render_trc([])
    assert trc.endswith("\n") and not trc.endswith("\n\n")
    assert trc.splitlines()[0] == ";$FILEVERSION=1.1"
    assert all(line.startswith(";") for line in trc.splitlines())
    asc = export.render_asc([], now=time.gmtime(0))
    lines = asc.splitlines()
    assert lines[0].startswith("date ") and lines[-1] == "End TriggerBlock"
    assert len(lines) == 5


def test_a_trc_line_pads_the_identifier_and_drops_the_trailing_blank_of_an_empty_frame():
    rows = [("10:00:00.000", "0x1A0 (tool state)", 2, "0102", 0.0), ("10:00:00.010", "7F", 0, "", 10.0), ("10:00:00.020", "0x7FF", 1, "ff", 10.0)]
    lines = export.render_trc(rows).splitlines()[-3:]
    assert lines[0] == "     1)        0.0  Rx    01A0  2   01 02"
    assert lines[1] == "     2)       10.0  Rx    007F  0"
    assert lines[2].endswith("07FF  1   FF")
    assert not any(line.endswith(" ") for line in lines)


def test_an_asc_line_keeps_the_identifier_in_a_column_of_fifteen_and_the_time_in_seconds():
    rows = [("10:00:00.000", "0x1A0 (tool state)", 2, "0102", 0.0), ("10:00:01.500", "7F", 0, "", 1500.0)]
    lines = export.render_asc(rows, now=time.gmtime(0)).splitlines()
    assert lines[4] == "   0.000000 1  " + "1A0".ljust(15) + " Rx   d 2 01 02"
    assert lines[5] == "   1.500000 1  " + "7F".ljust(15) + " Rx   d 0"
    assert lines[-1] == "End TriggerBlock"


def test_the_header_of_an_asc_trace_uses_the_given_time_in_both_places():
    now = time.strptime("2026-01-02 03:04:05", "%Y-%m-%d %H:%M:%S")
    lines = export.render_asc([], now=now).splitlines()
    stamp = "Fri Jan 02 03:04:05.000 2026"
    assert lines[0] == "date " + stamp
    assert lines[3] == "Begin Triggerblock " + stamp


def test_the_identifier_is_read_up_to_the_first_space_and_without_its_prefix():
    assert export._id_hex("0x1A0 (name with spaces)") == "1A0"
    assert export._id_hex("1A0") == "1A0"
    assert export._id_hex(0x1A0) == str(0x1A0)  # a number is written as it is, never reformatted


@pytest.mark.parametrize("fmt", ["", "TRC", "Asc", "trc ", None, "csv"])
def test_only_the_two_exact_names_are_formats(fmt):
    with pytest.raises(ValueError, match="unknown trace format"):
        export.render([], fmt)


def test_render_hands_the_time_to_the_asc_writer_and_ignores_it_for_trc():
    now = time.gmtime(0)
    assert export.render([], "asc", now) == export.render_asc([], now)
    assert export.render([], "trc", now) == export.render_trc([])
