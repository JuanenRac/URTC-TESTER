# =============================================================================
# URTC Tester - Configuration, language/translation loading, and shared
# constants used by every other module in this project
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
from urtc_ui import DEFAULT_LANGUAGE, LANGUAGES, parse_bitrate
import sys
import os
import json
import re

from urtc_can import protocol, self_update, tools_catalog

try:
    import serial  # noqa: F401  (availability check only)
    HAVE_SERIAL = True
except ImportError:
    HAVE_SERIAL = False


TESTER_VERSION = "0.6.8"
TESTER_AUTHOR = "JuanenRac"

# THIS_HARDWARE_ID matches bootloader_common.h/firmware_common.h's own constant - used
# here only to flag a mismatch after connecting (a different board/rig
# answering than the one this was set up for), never to gate anything.
THIS_HARDWARE_ID = protocol.HARDWARE_ID_MAIN

BITRATE_DEFAULT_SLCAN_CODE = protocol.SLCAN_BITRATE_DEFAULT_CODE  # SLCAN's "Sx" bitrate codes: 8 = 1 Mbit/s, the speed of the bus of the tool heads
SLCAN_BITRATES = [
    ("10 kbit/s", "0"), ("20 kbit/s", "1"), ("50 kbit/s", "2"),
    ("100 kbit/s", "3"), ("125 kbit/s", "4"), ("250 kbit/s", "5"),
    ("500 kbit/s", "6"), ("800 kbit/s", "7"), ("1 Mbit/s", "8"),
]
DEFAULT_BITRATE_LABEL = next(label for label, code in SLCAN_BITRATES if code == BITRATE_DEFAULT_SLCAN_CODE)


def bitrate_bps_for_label(label):
    """Bits per second of a bitrate label such as "500 kbit/s" or "1 Mbit/s" (the default rate of the bus, 1 Mbit/s, when it is not recognised)."""
    try:
        return parse_bitrate(str(label))
    except ValueError:
        return protocol.BITRATE


if getattr(sys, "frozen", False):
    base_dir = os.path.dirname(sys.executable)
else:
    base_dir = os.path.dirname(os.path.abspath(__file__))
# what the person wrote (settings, identifiers, logs, plans) stays when the program updates itself into a new folder
data_dir = str(self_update.data_dir(base_dir))
LOGS_FOLDER = os.path.normpath(os.path.join(data_dir, "logs"))
CUSTOM_IDS_PATH = os.path.normpath(os.path.join(data_dir, "urtc_custom_ids.json"))
LANGUAGE_FOLDER = os.path.normpath(os.path.join(base_dir, "language"))
CONFIG_PATH = os.path.normpath(os.path.join(data_dir, "config.json"))
SELFTEST_LIMIT_DEFAULTS = {"cold_c": 60, "solder_max_c": 450, "printer_max_c": 300, "idle_rpm": 300}
SELFTEST_LIMIT_BOUNDS = {"cold_c": (20, 100), "solder_max_c": (100, 600), "printer_max_c": (100, 500), "idle_rpm": (0, 5000)}
AVAILABLE_LANGUAGES = list(LANGUAGES)  # the list every URTC program shares (urtc_ui)


def _read_config_file():
    """The settings as a dict; ``{}`` when there is no file yet; ``None`` when there is one that cannot be read as settings."""
    if not os.path.isfile(CONFIG_PATH):
        return {}
    try:
        with open(CONFIG_PATH, encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError, RecursionError):    # ValueError: not JSON, not UTF-8, or a number too long to read
        return None
    return data if isinstance(data, dict) else None


def config_damaged() -> bool:
    return _read_config_file() is None


def load_config():
    """Reads config.json next to this tool - currently just the language
    preference, but a plain dict so future settings can be added here
    without needing a new file or a schema migration. Missing file (first
    run) or a broken one (manual edit gone wrong) both fall back to an
    empty dict rather than crashing the tool - every read of a key from
    this uses .get() with a sensible default anyway."""
    return _read_config_file() or {}


def _keep_damaged_copy() -> None:
    try:
        with open(CONFIG_PATH, "rb") as f:
            content = f.read()
        with open(CONFIG_PATH + ".damaged", "wb") as f:
            f.write(content)
    except OSError:
        pass                                          # the file itself stays as it is anyway


def selftest_limits(config=None):
    """The thresholds the self-test judges the telemetry by, from ``selftest_limits`` in config.json (a number that is not a whole number inside its bounds keeps the default).

    ``cold_c`` is the tip or nozzle temperature up to which a heater that was told to switch off counts as off (above it the self-test says unknown, not pass);
    ``solder_max_c`` and ``printer_max_c`` are the highest temperatures a reading may have before it counts as a fault; ``idle_rpm`` is the speed up to which a
    drill that was told to stop counts as stopped."""
    limits = dict(SELFTEST_LIMIT_DEFAULTS)
    given = (load_config() if config is None else config).get("selftest_limits")
    if isinstance(given, dict):
        for name, (low, high) in SELFTEST_LIMIT_BOUNDS.items():
            value = given.get(name)
            if isinstance(value, int) and not isinstance(value, bool) and low <= value <= high:
                limits[name] = value
    return limits


KEEPALIVE_DEFAULTS = {"interval_ms": None, "single_io_thread": False}
KEEPALIVE_INTERVAL_BOUNDS_MS = (20, 200)  # the watchdog of a heater, a drill or a laser is 250 ms (the same limits as the keepalive_ms of a plan step)


def keepalive_settings(config=None):
    """How the commands the firmware drops again if they are not refreshed are repeated, from ``keepalive`` in config.json.

    ``interval_ms`` (a whole number from 20 to 200) replaces the period of every repeated command; ``None`` (the default) keeps the period each tool already has.
    ``single_io_thread`` (true or false, false by default) repeats all of them from one shared thread instead of one thread each. Anything that is not exactly
    that (a text, a boolean where a number goes, a number outside the limits) keeps the default of its own field."""
    settings = dict(KEEPALIVE_DEFAULTS)
    given = (load_config() if config is None else config).get("keepalive")
    if isinstance(given, dict):
        value = given.get("interval_ms")
        low, high = KEEPALIVE_INTERVAL_BOUNDS_MS
        if isinstance(value, int) and not isinstance(value, bool) and low <= value <= high:
            settings["interval_ms"] = value
        if given.get("single_io_thread") is True:
            settings["single_io_thread"] = True
    return settings


WINDOW_DEFAULTS = {"width": 1440, "height": 900, "min_width": 1080, "min_height": 680, "screen_fraction": 0.95}
WINDOW_BOUNDS = {"width": (640, 7680), "height": (480, 4320), "min_width": (480, 7680), "min_height": (360, 4320)}
WINDOW_FRACTION_BOUNDS = (0.5, 1.0)


def window_settings(config=None):
    """The size of the window, from ``window`` in config.json: ``width`` and ``height`` it opens with, ``min_width`` and ``min_height`` below which the layout does not shrink,
    and ``screen_fraction`` (0.5 to 1.0) of the free area of the screen that the window may take. A value that is not a whole number inside its bounds keeps the default of its own field."""
    settings = dict(WINDOW_DEFAULTS)
    given = (load_config() if config is None else config).get("window")
    if isinstance(given, dict):
        for key, (low, high) in WINDOW_BOUNDS.items():
            value = given.get(key)
            if isinstance(value, int) and not isinstance(value, bool) and low <= value <= high:
                settings[key] = value
        fraction = given.get("screen_fraction")
        low_f, high_f = WINDOW_FRACTION_BOUNDS
        if isinstance(fraction, (int, float)) and not isinstance(fraction, bool) and low_f <= fraction <= high_f:
            settings["screen_fraction"] = float(fraction)
    return settings


def window_geometry(available_width, available_height, settings=None):
    """The opening and the minimum size of the window for a screen whose free area is ``available_width`` x ``available_height`` (0 or a bad value: the screen is not known).

    The window opens at its configured size but never larger than ``screen_fraction`` of the free area, so on a small screen it fits instead of hanging off the edge; the minimum is
    the configured one, lowered to that size when the screen is smaller. The window stays resizable: this only chooses where it starts and how far it may shrink."""
    settings = window_settings() if settings is None else settings

    def fit(wanted, available):
        known = isinstance(available, (int, float)) and not isinstance(available, bool) and available > 0
        return min(wanted, int(available * settings["screen_fraction"])) if known else wanted

    width = fit(settings["width"], available_width)
    height = fit(settings["height"], available_height)
    return {"width": width, "height": height, "minimumWidth": min(settings["min_width"], width), "minimumHeight": min(settings["min_height"], height)}


CLEAR_ERROR_DEFAULTS = {"confirm": True}


def clear_error_settings(config=None):
    """Whether the button that lifts a latched error of the head asks first, from ``clear_error`` in config.json.

    ``confirm`` is true by default: only an explicit false lets the button send at once. The command itself works only on a head whose CLEAR_ERROR switch was
    turned on (and the head refuses it unless it is cool and every actuator is at zero), so the question is a second guard, not the only one. Anything that is
    not exactly false keeps the default."""
    settings = dict(CLEAR_ERROR_DEFAULTS)
    given = (load_config() if config is None else config).get("clear_error")
    if isinstance(given, dict) and given.get("confirm") is False:
        settings["confirm"] = False
    return settings


def printer_heater_only_frame(config=None) -> bool:
    """True when the keepalive of the printer heater uses the frame of 2 bytes of 0x170 (the setpoint alone, the extruder left as it is): ``keepalive.printer_heater_only_frame``
    in config.json. Off unless it is exactly true: a head whose firmware does not know the short frame would let its watchdog cut the heater."""
    given = (load_config() if config is None else config).get("keepalive")
    return isinstance(given, dict) and given.get("printer_heater_only_frame") is True


def keepalive_period_s(default_s, settings=None):
    """The period in seconds a repeated command really uses: the configured one when there is one, else the tool's own ``default_s``."""
    settings = keepalive_settings() if settings is None else settings
    return settings["interval_ms"] / 1000.0 if settings.get("interval_ms") else default_s


POWER_GUARD_DEFAULTS = {"enabled": True, "rise_percent": 10}
POWER_GUARD_RISE_BOUNDS = (0, 500)


def power_guard_settings(config=None):
    """When raising the value of a tool that is already on needs the person to confirm again, from ``power_guard`` in config.json.

    A tool that repeats its command (a heater, a drill, the laser) took the value the person confirmed when it was switched on. ``rise_percent`` (a whole
    number from 0 to 500, 10 by default) is how much that value may change, up or down, without asking again; switching off never asks. ``enabled`` (true by
    default) is the switch: only an explicit false turns the question off. Anything else (a text, a boolean where a number goes, a number outside the
    limits) keeps the default of its own field."""
    settings = dict(POWER_GUARD_DEFAULTS)
    given = (load_config() if config is None else config).get("power_guard")
    if isinstance(given, dict):
        if given.get("enabled") is False:
            settings["enabled"] = False
        value = given.get("rise_percent")
        low, high = POWER_GUARD_RISE_BOUNDS
        if isinstance(value, int) and not isinstance(value, bool) and low <= value <= high:
            settings["rise_percent"] = value
    return settings


def power_change_needs_confirmation(confirmed, new, settings=None):
    """True when ``new`` differs from ``confirmed`` by more than the allowed percentage, up or down (a rise from zero always counts).

    A value of zero or less is the tool being switched off, which never asks: stopping is always one press away."""
    settings = power_guard_settings() if settings is None else settings
    if not settings.get("enabled", True):
        return False
    if isinstance(confirmed, bool) or isinstance(new, bool) or not isinstance(confirmed, (int, float)) or not isinstance(new, (int, float)):
        return False
    if new <= 0:
        return False
    limit = confirmed * settings.get("rise_percent", POWER_GUARD_DEFAULTS["rise_percent"]) / 100.0
    return abs(new - confirmed) > limit


power_rise_needs_confirmation = power_change_needs_confirmation  # the name of the first version, kept for callers that still use it


def bus_health_thresholds(config=None):
    """The thresholds of the bus-health warnings from ``bus_health`` in config.json: ``tec_warn``, ``rec_warn`` and ``bus_off_warn`` (whole numbers from 1 to 255; a value
    outside keeps its default) and ``legacy_heads`` (names or serial numbers of the heads built for 500 kbit/s)."""
    from urtc_can import bus_health
    return bus_health.thresholds_from_config((load_config() if config is None else config).get("bus_health"))


def evidence_signing_settings(config=None):
    """(enabled, key file) for the Ed25519 signature of the evidence records, from config.json.

    ``sign_evidence`` is off unless it is exactly ``true`` (a text, a number or anything else keeps it off: a switch that is not clearly on is off).
    ``record_key_file`` names the file that holds the key seed; empty means the default of the signing module (``~/.urtc-keys/records_ed25519.key``,
    or the file of ``URTC_RECORD_KEY_FILE``). The key itself is never read here, logged or printed."""
    from urtc_can import record_signing

    return record_signing.signing_settings(load_config() if config is None else config)


def trusted_keys_store(config=None):
    """(trust store, problems) from config.json: ``"trusted_keys": {"alias": "<public key, 64 hexadecimal digits>"}``.

    Only public keys, never a seed. The history and the report say "signed by <alias>" for a good signature by one of these keys, and "unknown key" for a good
    signature by any other. An entry that is not a public key is left out (so it is not trusted) and named in the problems, without its value."""
    from urtc_can import record_signing

    return record_signing.trust_store_from_config(load_config() if config is None else config)


def save_config(updates):
    """Merges updates into whatever's already in config.json and writes
    the result back - merges rather than overwrites wholesale, so saving
    one setting (e.g. language) never clobbers some other setting a
    future version of this tool might have already written there.
    Failure to write (read-only filesystem, permissions) is logged by the
    caller if it wants to, not raised here - a missing saved preference
    is a minor inconvenience, not worth crashing over. Written atomically
    (temp file + os.replace()) - a plain open(..., "w") would leave the
    real file truncated or half-written if the process was interrupted
    mid-write.

    A file that is there but cannot be read as settings (a comma too many after a manual edit) is never overwritten: it holds the trusted
    keys among other things. A copy is left next to it and nothing is saved until the person repairs or removes it."""
    current = _read_config_file()
    if current is None:
        _keep_damaged_copy()
        return False
    current.update(updates)
    tmp_path = CONFIG_PATH + ".tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(current, f, indent=2)
        os.replace(tmp_path, CONFIG_PATH)
        return True
    except OSError:
        try:
            os.remove(tmp_path)
        except OSError:
            pass
        return False


def load_language(name):
    """Reads language/<name>.lng - a plain UTF-8 KEY=Value text file, one
    entry per line, '#' - prefixed lines and blank lines ignored, and a
    literal two-character \\n inside a value unescaped into a real
    newline (for the handful of multi-line messagebox strings). Falls
    back to an empty dict if the file is missing or unreadable, so the
    caller's own fallback-to-key-itself behavior in _() takes over rather
    than crashing the tool over a missing/corrupt translation file."""
    path = os.path.join(LANGUAGE_FOLDER, f"{name}.lng")
    # name comes from urtc_config.json - not sanitized before this point,
    # so a manipulated config file could otherwise smuggle in a path
    # separator or "../" sequence and make this read a file outside
    # LANGUAGE_FOLDER entirely. Restricting to a plain filename-safe
    # character set closes that off regardless of what's actually in the
    # AVAILABLE_LANGUAGES list.
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        return {}
    result = {}
    try:
        with open(path, encoding="utf-8-sig") as f:
            for line in f:
                line = line.rstrip("\n").rstrip("\r")
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _sep, value = line.partition("=")
                result[key.strip()] = value.replace("\\n", "\n")
    except (OSError, UnicodeDecodeError):
        return {}
    return result


_config = load_config()
_current_language = _config.get("language", DEFAULT_LANGUAGE)

# What a test plan does with an identifier that changes what the board is (the bootloader, an update of the expansion slave, an erase, a setting that is kept after a
# restart): "confirm" (the default) asks the operator before it is sent, "allow" sends it as plans used to and "refuse" never sends it. Any other word counts as "refuse".
PLAN_DANGEROUS_CHOICES = ("allow", "confirm", "refuse")
PLAN_DANGEROUS_IDS = str(_config.get("plan_dangerous_ids", "confirm")).strip().lower() or "confirm"
if PLAN_DANGEROUS_IDS not in PLAN_DANGEROUS_CHOICES:
    PLAN_DANGEROUS_IDS = "refuse"
_translations = load_language(_current_language)
if not _translations and _current_language != DEFAULT_LANGUAGE:
    # Saved preference pointed at a language file that's now missing/broken
    # (moved, deleted, hand-edited badly) - falls back to English rather
    # than showing raw translation keys throughout the entire UI.
    _current_language = DEFAULT_LANGUAGE
    _translations = load_language(DEFAULT_LANGUAGE)


def _(key, **kwargs):
    """Looks up key in the currently loaded language file and applies any
    keyword substitutions (e.g. _("GREETING", name=x) for a string
    containing {name}). Falls back to the key itself, visibly
    un-translated, if the key is missing from the file entirely - a
    visible wrong string in the UI is far easier to notice and report
    than a silent KeyError crashing the tool."""
    text = _translations.get(key, key)
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, IndexError):
            return text
    return text


# Log lines of the Qt Quick deck start with an upper-case word (PORT_SCAN, SELFTEST_FAILED ...);
# the word is looked up as QTLOG_<WORD> in the language file and shown in the chosen language.
# For these words the label is a whole sentence and the English detail that follows is dropped.
_LOG_LABEL_ONLY = frozenset({
    "AOI_BLOCKED", "AUTODETECT_ACTIVE_PHASE", "BUS_MONITOR_BLOCKED", "BUS_MONITOR_EXPORT_EMPTY", "ERROR",
    "FEEDER_RESET_BLOCKED", "FLYING_PROBE_CONFIG_BLOCKED", "PANEL_POWER_RAISE_BLOCKED", "PASSIVE_CAPTURE_BLOCKED", "PASTE_CONFIG_BLOCKED",
    "PASTE_PULSE_BLOCKED", "PORT_SCAN_BLOCKED", "PROBE_BLOCKED", "READOUT_EXPORT_EMPTY", "WATCHDOG_BLOCKED",
    "WELD_PULSE_BLOCKED",
})

# The fixed English sentences that follow a token (shared by several tokens) and the language key of their translation.
_LOG_DETAILS = {
    "profile identity/active-check gate not satisfied": "QTLOGD_GATE_ACTIVE",
    "profile identity/connection gate not satisfied": "QTLOGD_GATE_CONNECTION",
    "a live readout holds the bus": "QTLOGD_HOLDS_BUS",
    "not connected or not in active-check mode": "QTLOGD_NOT_ACTIVE",
    "steps must be an integer": "QTLOGD_STEPS_INT",
    "steps outside 1..4294967295": "QTLOGD_STEPS_RANGE",
    "a watch is already running": "QTLOGD_WATCH_RUNNING",
    "speed must be an integer in range": "QTLOGD_DRILL_SPEED",
    "extruder steps/temperature must be integers in range": "QTLOGD_PRINTER_STEPS",
    "hotend fan power must be an integer in range": "QTLOGD_PRINTER_FAN",
    "no response": "QTLOGD_NO_RESPONSE",
    "gains must be numbers from 0 to 600": "QTLOGD_PID_GAINS",
}


def translate_log_line(message):
    """Shows a Qt Quick log line in the interface language. A line that does not start
    with a known word is returned unchanged. Only the shown line is translated: the exported
    session log keeps the English original."""
    token, _sep, rest = str(message).partition(" ")
    if token and token.replace("_", "").isalnum() and token.upper() == token:
        label = _translations.get("QTLOG_" + token)
        if label:
            if rest and token not in _LOG_LABEL_ONLY:
                rest = _translations.get(_LOG_DETAILS.get(rest, ""), rest)
                return f"{label}: {rest}"
            return label
    return str(message)

def translate_status(message):
    """Shows the status line of the window in the interface language. The status is a few uppercase English words (``CONNECTED COM3``): the
    longest run of words from the start that has a text (``QTSTATUS_<WORDS>``) is translated and what follows (the port, the bit rate) is kept.
    A status without a text is returned unchanged; a token such as ``SWD_FLASH_COMPLETE`` goes through ``translate_log_line``."""
    text = str(message)
    words = text.split(" ")
    for count in range(len(words), 0, -1):
        key = "QTSTATUS_" + re.sub(r"[^A-Z0-9]+", "_", " ".join(words[:count])).strip("_")
        label = _translations.get(key)
        if label:
            return " ".join([label, *words[count:]])
    return translate_log_line(text)


def _load_custom_id_names():
    """Optional, not included by default: urtc_custom_ids.json next to
    this script, mapping hex ID strings to friendly names - e.g.
    {"0x199": "My Expansion Sensor"}. Lets someone testing a custom
    expansion board or addition give their own IDs a readable name in the
    Raw Bus Monitor without needing to modify this tool's source at all.
    Missing file is silent (this is opt-in); a present-but-broken file is
    logged and ignored rather than crashing the tool over a typo."""
    if not os.path.isfile(CUSTOM_IDS_PATH):
        return {}
    try:
        with open(CUSTOM_IDS_PATH, encoding="utf-8-sig") as f:
            raw = json.load(f)
        if not isinstance(raw, dict):
            print(f"WARNING: {CUSTOM_IDS_PATH} must hold a JSON object of IDs and names - ignoring it.", file=sys.stderr)
            return {}
        result = {}
        for key, name in raw.items():
            try:
                result[int(key, 0)] = str(name)
            except (ValueError, TypeError):
                continue  # one bad entry doesn't invalidate the rest of the file
        return result
    except (OSError, ValueError, RecursionError):    # ValueError: not JSON, not UTF-8, or a number too long to read
        return {}


CUSTOM_ID_NAMES = _load_custom_id_names()

if getattr(sys, "frozen", False):
    ICON_IMAGE_PATH = os.path.normpath(os.path.join(getattr(sys, "_MEIPASS"), "assets", "urtc_icon.png"))
else:
    ICON_IMAGE_PATH = os.path.normpath(os.path.join(base_dir, "assets", "urtc_icon.png"))


def list_serial_ports():
    ports = []
    if HAVE_SERIAL:
        import serial.tools.list_ports
        ports = [p.device for p in serial.tools.list_ports.comports()]
    return ports

# CAN protocol constants - every ID this tool can send or receive, matching
# CANBUS.TXT exactly (kept as one flat block here rather than split per
# tool, since several - like 0x100 and 0x110/0x111 - are global and used
# regardless of which tool profile is active).
# =============================================================================
CAN_ID_IMPACT_EVENT      = protocol.CAN_ID_IMPACT_EVENT  # Scan probe - max priority, event-driven
CAN_ID_GLOBAL_STATUS     = protocol.CAN_ID_GLOBAL_STATUS  # Status LED + ring LED + OLED night mode - any tool
CAN_ID_QUERY_ACTIVE_TOOL = protocol.CAN_ID_QUERY_ACTIVE_TOOL  # Query which tool profile is active + quick state
CAN_ID_ACTIVE_TOOL_RESP  = protocol.CAN_ID_ACTIVE_TOOL_RESP  # Answers CAN_ID_QUERY_ACTIVE_TOOL
CAN_ID_MOTION_CMD        = protocol.CAN_ID_MOTION_CMD  # Stepper dir+steps - dispensers/screwdriver/grippers, and (doc #16) the soldering iron's own wire feeder
CAN_ID_SOLDER_SETPOINT   = protocol.CAN_ID_SOLDER_SETPOINT  # T12 setpoint temperature
# The firmware refuses a setpoint above this (soldering iron, hot air) and declares a latched CRITICAL ERROR (firmware_control_thermal.c): no screen offers more.
SETPOINT_MAX_C = 445
CAN_ID_SOLDER_FEEDER_RESET = protocol.CAN_ID_SOLDER_FEEDER_RESET  # Reset wire feeder's own open-loop position to 0 - magic payload, see CANBUS.TXT
CAN_ID_SOLDER_FEEDER_POS   = protocol.CAN_ID_SOLDER_FEEDER_POS  # Query/response: wire feeder's own current position (signed steps)
CAN_ID_SOLDER_TELEMETRY  = protocol.CAN_ID_SOLDER_TELEMETRY  # T12 actual temperature only (DLC 2, no endstop byte), see CANBUS.TXT's own 0x135 note
CAN_ID_DRILL_CMD         = protocol.CAN_ID_DRILL_CMD  # BL4260 speed + direction
CAN_ID_VACUUM_TELEMETRY  = protocol.CAN_ID_VACUUM_TELEMETRY  # ADC reading + digital detect
CAN_ID_DRILL_TELEMETRY   = protocol.CAN_ID_DRILL_TELEMETRY  # Actual RPM + endstop
CAN_ID_AOI_CMD           = protocol.CAN_ID_AOI_CMD  # Ring mode + strobe period
CAN_ID_AOI_TELEMETRY     = protocol.CAN_ID_AOI_TELEMETRY  # Endstop only
CAN_ID_LASER_CMD         = protocol.CAN_ID_LASER_CMD  # Power + interlock
CAN_ID_LASER_TELEMETRY   = protocol.CAN_ID_LASER_TELEMETRY  # Endstop only
CAN_ID_3DP_THERMAL_MOTION = protocol.CAN_ID_PRINTER_THERMAL_MOTION  # Nozzle setpoint + extruder direction/steps
CAN_ID_3DP_LAYER_FAN_CMD  = protocol.CAN_ID_PRINTER_LAYERFAN_CMD  # Layer fan PWM
CAN_ID_3DP_HOTEND_TELEM   = protocol.CAN_ID_PRINTER_HOTEND_TELEMETRY  # Hotend actual temperature
CAN_ID_3DP_LAYER_FAN_RPM  = protocol.CAN_ID_PRINTER_LAYERFAN_RPM  # Layer fan actual RPM
CAN_ID_3DP_HOTEND_FAN_CMD = protocol.CAN_ID_PRINTER_HOTENDFAN_CMD  # Hotend fan PWM
CAN_ID_3DP_HOTEND_FAN_RPM = protocol.CAN_ID_PRINTER_HOTENDFAN_RPM  # Hotend fan actual RPM
CAN_ID_ELECTROMAGNET_CMD  = protocol.CAN_ID_ELECTROMAGNET_CMD  # Coil energize/release (nonzero=on)
CAN_ID_SPOT_WELD_CMD      = protocol.CAN_ID_SPOT_WELD_CMD  # Timed pulse, gated on the contact sensor
CAN_ID_UV_CURING_CMD      = protocol.CAN_ID_UV_CURING_CMD  # LED driver duty cycle, 0-255
CAN_ID_HOTAIR_CMD         = protocol.CAN_ID_HOTAIR_CMD  # Setpoint temp + blower duty (shares 0x135 telemetry with the soldering iron)
CAN_ID_CRIMPING_CMD       = protocol.CAN_ID_CRIMPING_CMD  # Same byte layout as 0x120, drives the expansion board's own driver instead
CAN_ID_ULTRASONIC_WELD_CMD = protocol.CAN_ID_ULTRASONIC_WELD_CMD  # Timed pulse, same as Spot Welder but no contact-sensor gate
CAN_ID_ADS1115_CONFIG     = protocol.CAN_ID_ADS1115_CONFIG  # Functional Testing Head - ADS1115 16-bit config register [BIG-ENDIAN]
CAN_ID_ADS1115_TRIGGER    = protocol.CAN_ID_ADS1115_TRIGGER  # Functional Testing Head - trigger a single-shot conversion
CAN_ID_ADS1115_RESULT     = protocol.CAN_ID_ADS1115_RESULT  # Functional Testing Head - query (empty payload), or the 2-byte raw result
CAN_ID_FLYING_PROBE_BASIC = protocol.CAN_ID_FLYING_PROBE_BASIC  # Functional Testing Head - basic onboard-ADC reading, automatic telemetry
CAN_ID_PASTE_JETTING_CONFIG = protocol.CAN_ID_PASTE_JETTING_CONFIG  # Local PWM channel + frequency config
CAN_ID_PASTE_JETTING_PULSE  = protocol.CAN_ID_PASTE_JETTING_PULSE  # Local PWM channel + duty + duration pulse
CAN_ID_THERMAL_TRIGGER    = protocol.CAN_ID_THERMAL_TRIGGER  # PCB Advanced Inspection - trigger a new capture
CAN_ID_THERMAL_STATUS     = protocol.CAN_ID_THERMAL_STATUS  # PCB Advanced Inspection - query (empty payload), or the 1-byte status
CAN_ID_THERMAL_RAW_CHUNK_REQ = protocol.CAN_ID_THERMAL_RAW_CHUNK_REQ  # PCB Advanced Inspection - request a raw pixel chunk (1 byte, chunk index)
CAN_ID_THERMAL_RAW_CHUNK  = protocol.CAN_ID_THERMAL_RAW_CHUNK  # PCB Advanced Inspection - raw pixel chunk data, 4 frames of 8 bytes
CAN_ID_THERMAL_CALIB_CHUNK_REQ = protocol.CAN_ID_THERMAL_CAL_CHUNK_REQ  # PCB Advanced Inspection - request a calibrated temperature chunk
CAN_ID_THERMAL_CALIB_CHUNK = protocol.CAN_ID_THERMAL_CAL_CHUNK  # PCB Advanced Inspection - calibrated temperature chunk data, 4 frames of 8 bytes
CAN_ID_EXP_SPI_CMD        = protocol.CAN_ID_EXPANSION_SPI_REQ  # Generic SPI passthrough request, for CONN_EXPANSION
CAN_ID_EXP_SPI_RESP       = protocol.CAN_ID_EXPANSION_SPI_RESP  # Answers CAN_ID_EXP_SPI_CMD
CAN_ID_QUERY_DIAG0        = protocol.CAN_ID_EXPANSION_DIAG0_REQ  # Query TMC_DIAG0's current level
CAN_ID_DIAG0_RESP         = protocol.CAN_ID_EXPANSION_DIAG0_RESP  # Answers CAN_ID_QUERY_DIAG0
CAN_ID_QUERY_FRAM_STATE = protocol.CAN_ID_FRAM_QUERY  # Query the FM24CL64B's recovered state
CAN_ID_FRAM_STATE_RESP  = protocol.CAN_ID_FRAM_STATE_RESP  # Answers CAN_ID_QUERY_FRAM_STATE, also sent after an erase
CAN_ID_QUERY_THERMAL_STATS = protocol.CAN_ID_THERMAL_STATS_QUERY  # Query lifetime thermal counters (URTC firmware 0.3.3+)
CAN_ID_THERMAL_STATS_RESP  = protocol.CAN_ID_THERMAL_STATS_RESP  # Answers CAN_ID_QUERY_THERMAL_STATS
CAN_ID_BLACKBOX_QUERY  = protocol.CAN_ID_BLACKBOX_QUERY      # Asks for one chunk of the fault recorder (tester_extras.py)
CAN_ID_BLACKBOX_CHUNK  = protocol.CAN_ID_BLACKBOX_CHUNK      # Four frames of eight bytes make one chunk
CAN_ID_CRASH_DUMP_QUERY = protocol.CAN_ID_CRASH_DUMP_QUERY    # Asks for the registers the last HardFault left (firmware built with the crash capture on)
CAN_ID_CRASH_DUMP_RESP  = protocol.CAN_ID_CRASH_DUMP_RESP     # Six frames of eight bytes make the 48-byte record
CAN_ID_SET_FEATURES  = protocol.CAN_ID_SET_FEATURES          # Switches the optional firmware functions (persistent)
CAN_ID_FEATURES_RESP  = protocol.CAN_ID_FEATURES_RESP        # Answers CAN_ID_SET_FEATURES, or an empty query
CAN_ID_CLEAR_ERROR  = protocol.CAN_ID_CLEAR_ERROR            # Lifts a latched critical error (feature CLEAR_ERROR); answered with CAN_ID_ACTIVE_TOOL_RESP
CAN_ID_PID_CONFIG     = protocol.CAN_ID_PID_CONFIG           # Heater PID: store the gains, start or abort the autotune, ask for the state
CAN_ID_PID_STATE      = protocol.CAN_ID_PID_STATE_RESP       # Gains in force, state and heater output; answers CAN_ID_PID_CONFIG or an empty query
CAN_ID_ERASE_FRAM       = protocol.CAN_ID_ERASE_FRAM  # Magic-payload erase - see ERASE_FRAM_MAGIC below
CAN_ID_EXPANSION_TYPE_RESP = protocol.CAN_ID_EXPANSION_TYPE_RESP  # Query (empty payload), or the response - see EXPANSION.TXT
CAN_ID_FREE_TOOL_CONFIG_RESP = protocol.CAN_ID_FREE_TOOL_CONFIG_RESP  # Query (empty payload), or the response - see EEPROM.TXT section 5
CAN_ID_PERIPHERAL_INFO_RESP = protocol.CAN_ID_PERIPHERAL_INFO_RESP  # Query (empty payload), or the response - see EEPROM.TXT section 6
CAN_ID_MLX_VARIANT_RESP = protocol.CAN_ID_MLX_VARIANT_RESP  # Query (empty payload), or the response - see CANBUS.TXT

# Same 7 configurations as the flasher's own list (flasher_config.py) - kept in sync manually
# since these two tools don't share a module.
EXPANSION_BOARD_TYPES = [
    "0 - None installed",
    "1 - Basic, TMC2209",
    "2 - Basic, TMC5160A",
    "3 - Advanced, TMC2209 + STM32F303CBT6",
    "4 - Advanced, TMC5160A + STM32F303CBT6",
    "5 - Basic, ADS1115 only (direct connection)",
    "6 - Basic, MLX9064x only (direct connection)",
]

# Same list as urtc_flasher.py's own MLX_SENSOR_VARIANTS - see that
# file's own comment for what this controls. 0 deliberately means "no
# sensor configured" rather than defaulting to any real sensor.
MLX_SENSOR_VARIANTS = [
    "0 - None installed",
    "1 - MLX90640 (32x24)",
    "2 - MLX90641 (16x12)",
    "3 - MLX90642 (32x24, onboard calc)",
]
# The ring light's strobe period is in MILLISECONDS and the firmware limits it to 1..500.
AOI_STROBE_MAX_MS = 500
AOI_STROBE_DEFAULT_MS = 5
ERASE_FRAM_MAGIC = protocol.MAGIC_ERASE_FRAM
SOLDER_FEEDER_RESET_MAGIC = protocol.MAGIC_SOLDER_FEEDER_RESET  # ASCII "RSP0": reset the wire feeder position to 0
CAN_ID_QUERY_VERSION     = protocol.CAN_ID_QUERY_VERSION  # Answered by app or bootloader, whichever's running
CAN_ID_VERSION_RESPONSE  = protocol.CAN_ID_VERSION_RESPONSE
CAN_ID_VERSION_PATCH_RESPONSE = protocol.CAN_ID_VERSION_PATCH_RESPONSE  # companion of 0x7F9: patch number of the installed application (URTC firmware 0.3.5+)
VERSION_PATCH_GRACE_S = protocol.VERSION_PATCH_GRACE_MS / 1000.0  # how long after 0x7F9 the companion frame is waited for

# Built-in names from every CAN_ID_* constant above (via globals(), so the list cannot drift), under whatever urtc_custom_ids.json loaded:
# setdefault leaves a custom rename of a standard ID in place.
for _name, _value in list(globals().items()):
    if _name.startswith("CAN_ID_") and isinstance(_value, int):
        CUSTOM_ID_NAMES.setdefault(_value, _name[len("CAN_ID_"):].replace("_", " ").title())
del _name, _value

# The names (and the kind of each tool) come from the tool profiles of URTC-COMMON (urtc_can/tools_catalog.py).
TOOL_NAMES = dict(tools_catalog.TOOL_NAMES)
TOOL_KINDS = dict(tools_catalog.TOOL_KINDS)
# 7 tool IDs all share the exact same motion command (0x120) - a plain
# stepper with direction + step count, differing only in what's physically
# attached, not in the protocol.
MOTION_TOOL_IDS = {1, 2, 3, 6, 7, 12, 16}



def format_thermal_stats(stats):
    """Display text for a decode_thermal_stats() result (None = no answer)."""
    if stats is None:
        return _("LBL_THERMAL_STATS_NO_RESPONSE")
    hours = stats["heater_on_seconds"] / 3600.0
    text = _("LBL_THERMAL_STATS_TEXT", faults=stats["fault_count"], hours=f"{hours:.2f}",
             last=stats["last_fault_name"] or _("VAL_NONE"))
    if not stats["persisted"]:
        text += "\n" + _("LBL_THERMAL_STATS_NOT_PERSISTED")
    return text
