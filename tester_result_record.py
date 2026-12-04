# =============================================================================
# URTC-TESTER - tester_result_record.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""A test result that can be checked away from the computer that produced it.

A bare PASS says nothing about what it was run against. A `ResultRecord`
ties the outcome to the adapter, the firmware, the bus settings and a log
artefact identified by its SHA-256, and round-trips through JSON so it can
be attached to a build or a ticket. The log's hash is verified when the
record is loaded back, so an edited log no longer matches its result.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path

OUTCOMES = ("pass", "fail", "error", "skipped", "unknown")


class RecordError(ValueError):
    pass


@dataclass(frozen=True)
class ResultRecord:
    test_name: str
    outcome: str
    adapter: str
    firmware_version: str
    bus: str
    bitrate: int
    log_file: str
    log_sha256: str
    detail: str = ""

    def __post_init__(self) -> None:
        for name in ("test_name", "adapter", "firmware_version", "bus", "log_file"):
            if not str(getattr(self, name)).strip():
                raise RecordError(f"{name} must not be empty")
        if self.outcome not in OUTCOMES:
            raise RecordError(f"outcome must be one of {OUTCOMES}, got {self.outcome!r}")
        if isinstance(self.bitrate, bool) or not isinstance(self.bitrate, int) or self.bitrate <= 0:
            raise RecordError(f"bitrate must be a positive integer, got {self.bitrate!r}")
        if len(self.log_sha256) != 64 or any(c not in "0123456789abcdef" for c in self.log_sha256):
            raise RecordError("log_sha256 must be 64 lowercase hexadecimal digits")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def make_record(
    *, test_name: str, outcome: str, adapter: str, firmware_version: str, bus: str, bitrate: int, log_path: Path, detail: str = ""
) -> ResultRecord:
    """Build a record from a log file that already exists; its hash is taken now."""
    return ResultRecord(
        test_name=test_name,
        outcome=outcome,
        adapter=adapter,
        firmware_version=firmware_version,
        bus=bus,
        bitrate=bitrate,
        log_file=log_path.name,
        log_sha256=_sha256(log_path),
        detail=detail,
    )


def save_record(record: ResultRecord, path: Path) -> None:
    path.write_text(json.dumps(asdict(record), indent=2, sort_keys=True) + "\n", encoding="utf-8")


def evidence_record(record: ResultRecord, *, tool_version: str, timestamp_utc: str | None = None, operator: str = "") -> dict:
    """The result as a ``urtc-evidence/1`` record, the shape the flasher and the updater use for what they did.

    The result record has no time of its own: the time of the call (UTC) is used unless one is given. Raises ``ValueError`` when something does not
    fit the shape (a firmware version that is not a number is simply left out).
    """
    from urtc_can import evidence

    stamp = timestamp_utc or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    return evidence.from_result_record(asdict(record), tool_version=tool_version, timestamp_utc=stamp, operator=operator)


def sign_evidence_record(evidence_dict: dict, key_file: str = "") -> dict:
    """The evidence record with its Ed25519 ``signature`` block, made with the key of this user (made on first use; ``key_file`` or the default).

    The signature shows who holds the key wrote the record and that it was not edited afterwards (the digest alone shows only the second). The key is never
    printed; a key file that cannot be read or is not a key raises ``ValueError`` with the file NAME only."""
    from urtc_can import record_signing

    try:
        return record_signing.sign_evidence(evidence_dict, record_signing.load_seed(key_file or None))
    except (record_signing.SigningError, OSError) as exc:
        raise ValueError(str(exc)) from exc


def save_evidence(record: ResultRecord, path: Path, *, tool_version: str, timestamp_utc: str | None = None, operator: str = "",
                  sign: bool = False, key_file: str = "") -> None:
    """Writes the evidence record of a result; with ``sign`` it carries the Ed25519 signature (off by default: see ``tester_config.evidence_signing_settings``).
    When signing is asked for and fails nothing is written, so an unsigned file never passes for a signed one."""
    body = evidence_record(record, tool_version=tool_version, timestamp_utc=timestamp_utc, operator=operator)
    if sign:
        body = sign_evidence_record(body, key_file)
    path.write_text(json.dumps(body, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def load_record(path: Path, log_directory: Path | None = None) -> ResultRecord:
    """Read a record back. When `log_directory` is given, the log must be there and match its hash."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        record = ResultRecord(**data)
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        raise RecordError(f"cannot read the result record: {exc}") from exc
    if log_directory is not None:
        log = log_directory / record.log_file
        if not log.is_file():
            raise RecordError(f"the log {record.log_file!r} is not in {log_directory}")
        if _sha256(log) != record.log_sha256:
            raise RecordError(f"the log {record.log_file!r} does not match the hash recorded with this result")
    return record


def session_manifest(log_text: str, **context: object) -> dict:
    """What a saved session log was recorded against.

    A debug bundle is not a pass/fail result, so it carries no outcome: it
    names the log by its SHA-256 (of the exact UTF-8 text stored in the
    bundle) and the settings in use, so the log can be shown to be unedited.
    """
    data = log_text.encode("utf-8")
    return {
        "log_file": "session_log.txt",
        "log_sha256": hashlib.sha256(data).hexdigest(),
        "log_bytes": len(data),
        **{key: str(value) for key, value in sorted(context.items())},
    }
