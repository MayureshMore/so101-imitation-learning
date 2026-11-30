"""Helpers shared by every evaltool subcommand: CSV reading, parsing, Markdown tables, errors.

Shared by all three workstreams. Change it only in a PR that all three owners review.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path


def read_rows(path: Path) -> tuple[list[str], list[tuple[int, dict[str, str]]]]:
    """Return (header, [(line_number, row)]) with whitespace stripped from every value."""
    if not path.exists() or path.stat().st_size == 0:
        return [], []
    with path.open(newline="") as f:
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
