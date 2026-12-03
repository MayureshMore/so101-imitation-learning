"""Helpers shared by every evaltool subcommand: CSV reading, parsing, Markdown tables, errors.

Shared by all three workstreams. Change it only in a PR that all three owners review.
"""

from __future__ import annotations

import csv
import hashlib
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path


def read_rows(path: Path) -> tuple[list[str], list[tuple[int, dict[str, str]]]]:
    """Return (header, [(line_number, row)]) with whitespace stripped from every value."""
    if not path.exists() or path.stat().st_size == 0:
        return [], []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            clean = {
                k.strip(): (v or "").strip()
                for k, v in row.items()
                if k is not None and isinstance(v, (str, type(None)))
            }
            if any(clean.values()):
                rows.append((reader.line_num, clean))
        return [h.strip() for h in (reader.fieldnames or [])], rows


# Values of recording_log.csv's `kept` column that mean the episode was kept. The SOP writes
# `yes` or `redo`; the other spellings are accepted so a hand-edited log still reads the same
# in every command.
KEPT_VALUES = ("yes", "y", "true", "1", "kept")


def is_kept(value: str) -> bool:
    return value.strip().lower() in KEPT_VALUES


def parse_spot(value: str) -> int:
    """Accept '3' or 'S3'."""
    text = value.strip().upper()
    if text.startswith("S"):
        text = text[1:]
    return int(text)


def parse_float(value: str) -> float | None:
    try:
        return float(value) if value else None
    except ValueError:
        return None


def pct(x: float) -> str:
    return f"{100 * x:.0f}%"


def md_table(headers: list[str], rows: list[list[object]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def fail(messages: list[str]) -> None:
    for m in messages:
        print(f"error: {m}", file=sys.stderr)
    sys.exit(1)


# ---------------------------------------------------------------------------- provenance
# Every results file records where it came from (team rules, section 5).


def git_commit(cwd: Path | None = None) -> tuple[str, bool]:
    """Return (HEAD commit SHA, whether tracked files have uncommitted changes).

    Returns ("unknown", False) outside a git checkout or when git is not installed.
    """
    where = cwd or Path(__file__).resolve().parent
    try:
        sha = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=where, capture_output=True, encoding="utf-8", check=True
        ).stdout.strip()
        status = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            cwd=where,
            capture_output=True,
            encoding="utf-8",
            check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return "unknown", False
    return sha, bool(status.strip())


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            digest.update(block)
    return digest.hexdigest()


def utc_now() -> str:
    """Current UTC time as 2026-11-30T14:05:00Z.

    Honours SOURCE_DATE_EPOCH (the reproducible-builds convention), so tests and reruns can fix the time.
    """
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    now = datetime.fromtimestamp(int(epoch), UTC) if epoch else datetime.now(UTC)
    return now.strftime("%Y-%m-%dT%H:%M:%SZ")
