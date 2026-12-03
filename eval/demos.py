"""`demos` subcommand and the recording_log.csv schema: episodes per spot, re-records, flaw tags.

Owner: ZP (recording demos).
"""

from __future__ import annotations

import argparse
import statistics
from collections import Counter
from pathlib import Path

from common import fail, md_table, parse_float, parse_spot, read_rows

LOG_FIELDS = ["dataset", "episode", "spot", "kept", "flaws", "duration_s", "notes"]


def cmd_demos(args: argparse.Namespace) -> None:
    header, raw = read_rows(args.log_csv)
    if not raw:
        fail([f"{args.log_csv} has no rows yet"])
    missing = [f for f in ("dataset", "spot", "kept") if f not in header]
    if missing:
        fail([f"{args.log_csv} is missing column(s): {', '.join(missing)}"])

    datasets: dict[str, list[dict]] = {}
    errors = []
    for line, r in raw:
        try:
            r["_spot"] = parse_spot(r["spot"])
        except ValueError:
            errors.append(f"{args.log_csv.name}:{line}: spot '{r['spot']}' is not a number like 3 or S3")
            continue
        datasets.setdefault(r["dataset"], []).append(r)
    if errors:
        fail(errors)

    out = ["# Recording log summary", ""]
    for name, rows in datasets.items():
        is_kept = [r["kept"].lower() in ("yes", "y", "true", "1", "kept") for r in rows]
        kept = [r for r, k in zip(rows, is_kept, strict=True) if k]
        redo = [r for r, k in zip(rows, is_kept, strict=True) if not k]
        spot_counts = Counter(r["_spot"] for r in kept)
        spots = sorted(set(spot_counts) | {r["_spot"] for r in rows})
        flaws = Counter(tag.strip() for r in kept for tag in r.get("flaws", "").split(";") if tag.strip())
        redo_reasons = Counter(r.get("notes", "") or "(no reason given)" for r in redo)
        times = [t for t in (parse_float(r.get("duration_s", "")) for r in kept) if t is not None]

        out += [f"## {name}", "", f"- Kept episodes: **{len(kept)}**, re-recorded attempts: **{len(redo)}**"]
        if times:
            out.append(
                f"- Episode time (kept): median {statistics.median(times):.1f} s, "
                f"range {min(times):.1f}–{max(times):.1f} s"
            )
        out += ["", md_table([f"S{s}" for s in spots], [[spot_counts[s] for s in spots]])]
        if spot_counts and max(spot_counts.values()) - min(spot_counts[s] for s in spots) > 1:
            out.append("\n**Spots are unevenly covered.** Record more at the low spots before training.")
        if flaws:
            out += ["", "Flaw tags:", "", md_table(["Tag", "Episodes"], flaws.most_common())]
        if redo_reasons:
            out += ["", "Re-record reasons:", "", md_table(["Reason", "Count"], redo_reasons.most_common())]
        out.append("")
    print("\n".join(out))


def add_parser(sub: argparse._SubParsersAction) -> None:
    d = sub.add_parser("demos", help="summarise the recording log")
    d.add_argument("log_csv", type=Path)
    d.set_defaults(func=cmd_demos)
