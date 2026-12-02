"""`rescore` subcommand: pick trials for a second scorer, who scores them without seeing SP's scores.

Owner: MM. See docs/decisions.md D8. The pick uses only each trial's `order`, never its outcome, so
filling in scores can't change which trials are picked.
"""

from __future__ import annotations

import argparse
import csv
import random
import sys
from pathlib import Path

from common import fail, read_rows

RESCORE_FIELDS = ["order", "experiment", "video_ref", "outcome", "failure_mode", "notes"]


def pick(rows: list[dict[str, str]], count: int, seed: int) -> list[dict[str, str]]:
    """Return `count` rows chosen at random with `seed`, in run order."""
    ordered = sorted(rows, key=lambda r: int(r["order"]))
    chosen = random.Random(seed).sample(ordered, min(count, len(ordered)))
    return sorted(chosen, key=lambda r: int(r["order"]))


def cmd_rescore(args: argparse.Namespace) -> None:
    header, raw = read_rows(args.trials_csv)
    if not raw:
        fail([f"{args.trials_csv} has no trial rows"])
    missing = [f for f in ("order", "experiment", "video_ref") if f not in header]
    if missing:
        fail([f"{args.trials_csv} is missing column(s): {', '.join(missing)}"])

    rows = [r for _, r in raw if r["experiment"] == args.experiment]
    if not rows:
        fail([f"{args.trials_csv} has no trials for experiment '{args.experiment}'"])
    bad_order = [r.get("order", "") for r in rows if not r.get("order", "").isdigit()]
    if bad_order:
        fail([f"order values that are not whole numbers: {', '.join(bad_order)}"])
    not_run = [r["order"] for r in rows if not r.get("video_ref")]
    if not_run:
        fail(
            [
                f"{len(not_run)} '{args.experiment}' trials have no video_ref yet (order {', '.join(not_run)}). "
                "Pick the rescore set once every trial has run, so the pick comes from all of them."
            ]
        )

    existing_header, existing = read_rows(args.append)
    if existing_header and existing_header != RESCORE_FIELDS:
        fail([f"{args.append} has columns {existing_header}, expected {RESCORE_FIELDS}"])
    if any(r["experiment"] == args.experiment for _, r in existing):
        fail([f"{args.append} already has a rescore set for '{args.experiment}'"])

    chosen = pick(rows, args.count, args.seed)
    if len(chosen) < args.count:
        print(f"warning: only {len(chosen)} trials in '{args.experiment}'; picking all of them", file=sys.stderr)

    new_file = not existing_header
    args.append.parent.mkdir(parents=True, exist_ok=True)
    with args.append.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=RESCORE_FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerows(
            {"order": r["order"], "experiment": args.experiment, "video_ref": r["video_ref"]} for r in chosen
        )

    print(f"Picked {len(chosen)} of {len(rows)} '{args.experiment}' trials (seed {args.seed}):")
    for r in chosen:
        print(f"  order {r['order']:>4}  {r['video_ref']}")
    print(
        f"Appended them to {args.append}. Score each one from its video, and don't look at the "
        "outcome columns in trials.csv until you're done."
    )


def add_parser(sub: argparse._SubParsersAction) -> None:
    r = sub.add_parser("rescore", help="pick trials for a second, blind scorer")
    r.add_argument("trials_csv", type=Path)
    r.add_argument("--experiment", required=True)
    r.add_argument("--count", type=int, default=10, help="trials to pick (default 10)")
    r.add_argument("--seed", type=int, default=0, help="random seed, so the pick can be reproduced")
    r.add_argument("--append", type=Path, required=True, help="rescore CSV to append to, e.g. results/rescore.csv")
    r.set_defaults(func=cmd_rescore)
