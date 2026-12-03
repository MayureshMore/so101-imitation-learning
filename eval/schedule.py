"""`schedule` subcommand and the trials.csv schema: a balanced, randomised trial order.

Owner: SP (trial protocol). KNOWN_MODES must match the modes in docs/failure_analysis.md.
"""

from __future__ import annotations

import argparse
import csv
import random
import sys
from pathlib import Path

from common import fail, read_rows

TRIAL_FIELDS = [
    "order",
    "experiment",
    "condition",
    "trial",
    "spot",
    "outcome",
    "failure_mode",
    "duration_s",
    "video_ref",
    "notes",
]
OUTCOMES = ("success", "partial", "fail")
KNOWN_MODES = ("missed_grasp", "dropped_cube", "hesitation", "wrong_spot", "no_return_home", "other")


def cmd_schedule(args: argparse.Namespace) -> None:
    if args.trials % args.spots:
        fail(
            [
                f"--trials {args.trials} is not a multiple of --spots {args.spots}; "
                "each spot must get the same number of trials"
            ]
        )
    if len(set(args.conditions)) != len(args.conditions):
        fail(["--conditions has a duplicate name"])

    existing: list[tuple[int, dict[str, str]]] = []
    if args.append:
        header, existing = read_rows(args.append)
        if header and header != TRIAL_FIELDS:
            fail([f"{args.append} has columns {header}, expected {TRIAL_FIELDS}"])
        taken = {(r["experiment"], r["condition"]) for _, r in existing}
        clash = [c for c in args.conditions if (args.experiment, c) in taken]
        if clash:
            fail(
                [
                    f"{args.append} already has trials for experiment '{args.experiment}', "
                    f"condition(s) {', '.join(clash)}. Use a new condition name or edit the file."
                ]
            )

    start = 1 + max((int(r["order"]) for _, r in existing if r.get("order", "").isdigit()), default=0)
    rng = random.Random(args.seed)
    rounds = args.trials // args.spots
    trial_no = {c: 0 for c in args.conditions}
    rows: list[dict[str, object]] = []
    blocks: list[tuple[str, list[int]]] = []

    for r in range(rounds):
        # ABBA counterbalancing: alternate which condition goes first in each round.
        order = args.conditions if r % 2 == 0 else list(reversed(args.conditions))
        for cond in order:
            spots = rng.sample(range(1, args.spots + 1), args.spots)
            blocks.append((cond, spots))
            for spot in spots:
                trial_no[cond] += 1
                rows.append(
                    {
                        "order": start + len(rows),
                        "experiment": args.experiment,
                        "condition": cond,
                        "trial": trial_no[cond],
                        "spot": spot,
                    }
                )

    if args.append:
        new_file = not existing and (not args.append.exists() or args.append.stat().st_size == 0)
        args.append.parent.mkdir(parents=True, exist_ok=True)
        with args.append.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=TRIAL_FIELDS)
            if new_file:
                writer.writeheader()
            writer.writerows(rows)
    else:
        writer = csv.DictWriter(sys.stdout, fieldnames=TRIAL_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    out = sys.stderr if not args.append else sys.stdout
    print(
        f"\nRun order for experiment '{args.experiment}' (seed {args.seed}), "
        f"{len(rows)} trials in {len(blocks)} blocks:",
        file=out,
    )
    o = start
    for i, (cond, spots) in enumerate(blocks, 1):
        spot_text = " ".join(f"S{s}" for s in spots)
        print(f"  block {i:>2}  {cond:<14} {spot_text}   (order {o}-{o + len(spots) - 1})", file=out)
        o += len(spots)
    print(
        f"\nEach block is one `scripts/eval.sh <policy> <eval_name> {args.spots}` call "
        "(two back-to-back blocks of the same condition can be one call). "
        "Add --resume=true from a condition's second call onward.",
        file=out,
    )
    if args.append:
        print(f"Appended {len(rows)} rows to {args.append}.", file=out)


def add_parser(sub: argparse._SubParsersAction) -> None:
    s = sub.add_parser("schedule", help="create a balanced, randomised trial order")
    s.add_argument("--experiment", required=True, help="e.g. quality, data_scale, generalization")
    s.add_argument("--conditions", nargs="+", required=True, help="e.g. clean50 sloppy50")
    s.add_argument("--trials", type=int, default=20, help="trials per condition (default 20)")
    s.add_argument("--spots", type=int, default=5, help="number of cube spots (default 5)")
    s.add_argument("--seed", type=int, default=0, help="random seed, so the order can be reproduced")
    s.add_argument("--append", type=Path, help="CSV file to append to; prints to stdout if omitted")
    s.set_defaults(func=cmd_schedule)
