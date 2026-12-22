# =============================================================================
# URTC Tester - bus-monitor trace export (.trc and .asc)
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Text renderers for the raw bus monitor's recorded frames, shared by the original window and the Qt Quick deck.

A row is ``(time, can_id, dlc, data_hex, dt_ms)`` exactly as the monitor tables hold them: ``time`` is
``"HH:MM:SS.mmm"``, ``can_id`` starts with the hex ID (``"0x1A0 (name)"`` or ``"1A0"``), ``data_hex`` is ``""``
for an empty frame. Both formats are the recognizable shape of the PEAK PCAN-View ``.trc`` and Vector ``.asc``
traces, not guaranteed byte-identical to what each vendor's own exporter writes.
"""
from __future__ import annotations

import re
import time


def parse_ts_to_seconds(ts_str):
    """``"HH:MM:SS.mmm"`` to seconds since midnight, or None when it cannot be read."""
    # int() alone also reads "-250", "+5", " 5", "2_5" and non-ASCII digits: a field of the stamp is plain ASCII digits or the stamp cannot be read.
    if not isinstance(ts_str, str):
        return None
    match = re.fullmatch(r"([0-9]+):([0-9]+):([0-9]+)\.([0-9]+)", ts_str)
    if match is None:
        return None
    h, m, s, ms = (int(x) for x in match.groups())
    return h * 3600 + m * 60 + s + ms / 1000.0


def offsets_ms(rows):
    """Offsets in milliseconds from the first readable timestamp.

    A row whose timestamp cannot be parsed falls back to a synthetic 10 ms spacing instead of failing the export.
    """
    parsed = [parse_ts_to_seconds(row[0]) for row in rows]
    t0 = next((t for t in parsed if t is not None), None)
    result = []
    for index, t in enumerate(parsed):
        if t is not None and t0 is not None:
            delta = t - t0
            if delta < 0:
                delta += 86400.0  # the clock of the monitor went past midnight between two frames: the trace keeps counting forward
            result.append(delta * 1000.0)
        else:
            result.append(index * 10.0)
    return result


def _id_hex(can_id):
    return str(can_id).split(" ")[0].replace("0x", "")


def spaced_bytes(data_hex):
    """``"0102FF"`` (or ``"01 02 ff"``) to ``"01 02 FF"``: the bytes of a frame separated by one space, upper case, as PCAN-View and CANalyzer write them.

    An empty frame stays empty. A text that is not whole bytes of hexadecimal digits (an odd number of digits, other characters) is kept as it came, so an
    export never fails or loses what the monitor showed.
    """
    text = "".join(str(data_hex or "").split())
    if len(text) % 2 or any(ch not in "0123456789abcdefABCDEF" for ch in text):
        return str(data_hex or "").strip()
    return " ".join(text[i:i + 2] for i in range(0, len(text), 2)).upper()


def render_trc(rows):
    """PEAK PCAN-View style trace text."""
    offsets = offsets_ms(rows)
    lines = [";$FILEVERSION=1.1", ";$STARTTIME=0", ";$COLUMNS=N,O,T,I,d,l,D", ";",
             ";   Message Number", ";   Time Offset (ms)", ";   Type", ";   ID (hex)",
             ";   Data Length Code", ";   Data Bytes (hex)", ";" + "-" * 80]
    for index, (_ts, can_id, dlc, data, _dt) in enumerate(rows, start=1):
        lines.append(f"{index:>6}) {offsets[index - 1]:>10.1f}  Rx    {_id_hex(can_id).zfill(4)}  {dlc}   {spaced_bytes(data)}".rstrip())
    return "\n".join(lines) + "\n"


def render_asc(rows, now=None):
    """Vector ASCII style trace text. ``now`` is a struct_time for the header (the current time by default)."""
    stamp = time.strftime("%a %b %d %H:%M:%S.000 %Y", now or time.localtime())
    offsets = offsets_ms(rows)
    lines = ["date " + stamp, "base hex  timestamps absolute", "internal events logged",
             "Begin Triggerblock " + stamp]
    for index, (_ts, can_id, dlc, data, _dt) in enumerate(rows):
        lines.append(f"   {offsets[index] / 1000.0:.6f} 1  {_id_hex(can_id):<15} Rx   d {dlc} {spaced_bytes(data)}".rstrip())
    lines.append("End TriggerBlock")
    return "\n".join(lines) + "\n"


def render(rows, fmt, now=None):
    """``fmt`` is ``"trc"`` or ``"asc"``."""
    if fmt == "trc":
        return render_trc(rows)
    if fmt == "asc":
        return render_asc(rows, now)
    raise ValueError(f"unknown trace format: {fmt}")
