#!/usr/bin/env python3
"""Schedule, score and summarise SO-101 evaluation trials. Uses only the standard library.

  schedule  append a balanced, randomised trial order to results/trials.csv
  report    summary, success by spot, failure modes and pairwise comparisons (Markdown)
  demos     summarise results/recording_log.csv: episodes per spot, re-records, flaw tags

Examples:
  python eval/evaltool.py schedule --experiment quality --conditions clean50 sloppy50 \\
      --trials 20 --spots 5 --seed 1 --append results/trials.csv
  python eval/evaltool.py report results/trials.csv --out results/RESULTS.md
  python eval/evaltool.py demos results/recording_log.csv
"""

from __future__ import annotations

import argparse
import csv
import math
import random
import statistics
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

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
LOG_FIELDS = ["dataset", "episode", "spot", "kept", "flaws", "duration_s", "notes"]


# ---------------------------------------------------------------------------- helpers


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


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """95% Wilson score interval for k successes in n trials."""
    if n == 0:
        return 0.0, 0.0
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def fisher_exact(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact p-value for the 2x2 table [[a, b], [c, d]]."""
    row1, row2, col1 = a + b, c + d, a + c
    total = row1 + row2

    def prob(x: int) -> float:
        return math.comb(row1, x) * math.comb(row2, col1 - x) / math.comb(total, col1)

    observed = prob(a)
    lo, hi = max(0, col1 - row2), min(row1, col1)
    p = sum(prob(x) for x in range(lo, hi + 1) if prob(x) <= observed * (1 + 1e-7))
    return min(1.0, p)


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


# ---------------------------------------------------------------------------- schedule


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
        with args.append.open("a", newline="") as f:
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


# ---------------------------------------------------------------------------- report


def load_trials(path: Path) -> tuple[list[dict], int, list[str]]:
    header, raw = read_rows(path)
    if not raw:
        fail([f"{path} has no trial rows"])
    missing = [f for f in ("experiment", "condition", "trial", "spot", "outcome", "failure_mode") if f not in header]
    if missing:
        fail([f"{path} is missing column(s): {', '.join(missing)}"])

    errors, warnings, trials, pending, seen = [], [], [], 0, {}
    for line, r in raw:
        where = f"{path.name}:{line}"
        if not r.get("outcome"):
            pending += 1
            continue
        outcome = r["outcome"].lower()
        mode = r.get("failure_mode", "").lower()
        if outcome not in OUTCOMES:
            errors.append(f"{where}: outcome '{r['outcome']}' must be one of {', '.join(OUTCOMES)}")
            continue
        try:
            spot = parse_spot(r["spot"])
        except ValueError:
            errors.append(f"{where}: spot '{r['spot']}' is not a number like 3 or S3")
            continue
        if outcome != "success" and not mode:
            errors.append(f"{where}: a '{outcome}' trial needs a failure_mode")
        if outcome == "success" and mode:
            warnings.append(f"{where}: success trial has failure_mode '{mode}'; ignored")
            mode = ""
        if mode and mode not in KNOWN_MODES:
            warnings.append(f"{where}: failure_mode '{mode}' is not in docs/failure_analysis.md")
        key = (r["experiment"], r["condition"], r["trial"])
        if key in seen:
            errors.append(f"{where}: duplicate trial {key} (first seen on line {seen[key]})")
        seen[key] = line
        trials.append(
            {
                "experiment": r["experiment"],
                "condition": r["condition"],
                "spot": spot,
                "outcome": outcome,
                "mode": mode,
                "duration": parse_float(r.get("duration_s", "")),
            }
        )
    if errors:
        fail(errors)
    return trials, pending, warnings


def cmd_report(args: argparse.Namespace) -> None:
    trials, pending, warnings = load_trials(args.trials_csv)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    if not trials:
        fail([f"{args.trials_csv}: no scored trials yet ({pending} still have a blank outcome)"])

    groups: dict[tuple[str, str], list[dict]] = {}
    for t in trials:
        groups.setdefault((t["experiment"], t["condition"]), []).append(t)
    spots = sorted({t["spot"] for t in trials})
    extra_modes = sorted({t["mode"] for t in trials if t["mode"]} - set(KNOWN_MODES))
    modes = list(KNOWN_MODES) + extra_modes

    out = [
        "# Results",
        "",
        f"Generated by `eval/evaltool.py report` from `{args.trials_csv.as_posix()}`. {len(trials)} scored trials.",
    ]
    if pending:
        out.append(f"**{pending} scheduled trials are not scored yet.**")

    summary = []
    for (exp, cond), ts in groups.items():
        c = Counter(t["outcome"] for t in ts)
        n, k = len(ts), c["success"]
        lo, hi = wilson(k, n)
        times = [t["duration"] for t in ts if t["outcome"] == "success" and t["duration"] is not None]
        summary.append(
            [
                exp,
                cond,
                n,
                k,
                c["partial"],
                c["fail"],
                f"{pct(k / n)} ({pct(lo)}–{pct(hi)})",
                f"{statistics.median(times):.1f}" if times else "–",
            ]
        )
    out += [
        "",
        "## Summary",
        "",
        md_table(
            [
                "Experiment",
                "Condition",
                "Trials",
                "Success",
                "Partial",
                "Fail",
                "Success rate (95% CI)",
                "Median time, successes (s)",
            ],
            summary,
        ),
        "",
        "The 95% interval is a Wilson score interval. With 20 trials it is wide; that is expected.",
    ]

    by_spot = []
    for (exp, cond), ts in groups.items():
        cells = []
        for s in spots:
            at = [t for t in ts if t["spot"] == s]
            cells.append(f"{sum(t['outcome'] == 'success' for t in at)}/{len(at)}" if at else "–")
        by_spot.append([exp, cond, *cells])
    out += [
        "",
        "## Success by cube spot",
        "",
        md_table(["Experiment", "Condition", *[f"S{s}" for s in spots]], by_spot),
    ]

    mode_rows = []
    for (exp, cond), ts in groups.items():
        c = Counter(t["mode"] for t in ts if t["outcome"] != "success")
        mode_rows.append([exp, cond, *[c[m] for m in modes], sum(c.values())])
    out += [
        "",
        "## Failure modes (partial and fail trials)",
        "",
        md_table(["Experiment", "Condition", *modes, "Total"], mode_rows),
    ]

    comparisons = []
    experiments = list(dict.fromkeys(exp for exp, _ in groups))
    for exp in experiments:
        conds = [c for e, c in groups if e == exp]
        for a, b in combinations(conds, 2):
            ta, tb = groups[(exp, a)], groups[(exp, b)]
            ka = sum(t["outcome"] == "success" for t in ta)
            kb = sum(t["outcome"] == "success" for t in tb)
            na, nb = len(ta), len(tb)
            p = fisher_exact(ka, na - ka, kb, nb - kb)
            comparisons.append([exp, a, b, f"{ka}/{na}", f"{kb}/{nb}", f"{100 * (ka / na - kb / nb):+.0f}", f"{p:.3f}"])
    if comparisons:
        out += [
            "",
            "## Comparisons",
            "",
            md_table(
                ["Experiment", "A", "B", "A success", "B success", "Difference (points)", "Fisher exact p"], comparisons
            ),
            "",
            "p is a two-sided Fisher exact test on success vs. not success. "
            "Treat p ≥ 0.05 as a trend, not a result. See docs/eval_protocol.md.",
        ]

    text = "\n".join(out) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text)
        print(f"wrote {args.out}", file=sys.stderr)
    print(text)


# ---------------------------------------------------------------------------- demos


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


# ---------------------------------------------------------------------------- main


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    s = sub.add_parser("schedule", help="create a balanced, randomised trial order")
    s.add_argument("--experiment", required=True, help="e.g. quality, data_scale, generalization")
    s.add_argument("--conditions", nargs="+", required=True, help="e.g. clean50 sloppy50")
    s.add_argument("--trials", type=int, default=20, help="trials per condition (default 20)")
    s.add_argument("--spots", type=int, default=5, help="number of cube spots (default 5)")
    s.add_argument("--seed", type=int, default=0, help="random seed, so the order can be reproduced")
    s.add_argument("--append", type=Path, help="CSV file to append to; prints to stdout if omitted")
    s.set_defaults(func=cmd_schedule)

    r = sub.add_parser("report", help="write the results tables as Markdown")
    r.add_argument("trials_csv", type=Path)
    r.add_argument("--out", type=Path, help="also write the report to this file")
    r.set_defaults(func=cmd_report)

    d = sub.add_parser("demos", help="summarise the recording log")
    d.add_argument("log_csv", type=Path)
    d.set_defaults(func=cmd_demos)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
