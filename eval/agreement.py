"""Scorer agreement (D8): the blind rescores in results/rescore.csv against the scores in results/trials.csv.

Owner: MM (statistical evaluation). `report --rescore results/rescore.csv` adds this section to
RESULTS.md: the share of trials where both scorers gave the same outcome, Cohen's kappa, and every
disagreement, so the first scorer can check it against the rubric.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from common import fail, md_table, pct, read_rows
from rescore import RESCORE_FIELDS
from schedule import OUTCOMES


def cohen_kappa(pairs: list[tuple[str, str]]) -> float | None:
    """Cohen's kappa for two scorers' labels on the same items.

    Returns None when kappa is undefined: no pairs, or both scorers gave every item the same single
    label, so agreement expected by chance is already 1.
    """
    n = len(pairs)
    if n == 0:
        return None
    observed = sum(a == b for a, b in pairs) / n
    first = Counter(a for a, _ in pairs)
    second = Counter(b for _, b in pairs)
    expected = sum(first[label] * second[label] for label in first) / (n * n)
    if expected >= 1:
        return None
    return (observed - expected) / (1 - expected)


def _mode(outcome: str, mode: str) -> str:
    return "" if outcome == "success" else mode.lower()


def load_pairs(trials_csv: Path, rescore_csv: Path) -> tuple[list[dict[str, str]], int]:
    """Return (pairs, pending): one pair per rescored trial, and how many rescore rows are still blank."""
    header, raw = read_rows(rescore_csv)
    if not raw:
        fail([f"{rescore_csv} has no rows; pick the trials with `evaltool rescore` first"])
    if header != RESCORE_FIELDS:
        fail([f"{rescore_csv} has columns {header}, expected {RESCORE_FIELDS}"])

    _, trial_raw = read_rows(trials_csv)
    by_order: dict[str, dict[str, str]] = {}
    repeated: set[str] = set()
    for _, t in trial_raw:
        order = t.get("order", "")
        if order in by_order:
            repeated.add(order)
        by_order[order] = t

    errors, pairs, pending = [], [], 0
    for line, r in raw:
        where = f"{rescore_csv.name}:{line}"
        if not r["outcome"]:
            pending += 1
            continue
        order = r["order"]
        t = by_order.get(order)
        if t is None:
            errors.append(f"{where}: order {order} is not in {trials_csv.name}")
            continue
        if order in repeated:
            errors.append(f"{where}: order {order} appears more than once in {trials_csv.name}")
            continue
        if (t.get("experiment", ""), t.get("video_ref", "")) != (r["experiment"], r["video_ref"]):
            errors.append(
                f"{where}: order {order} is {t.get('experiment', '')} / {t.get('video_ref', '') or 'no video'} "
                f"in {trials_csv.name}, but {r['experiment']} / {r['video_ref']} here; were they picked from "
                "another trials file?"
            )
            continue
        second = r["outcome"].lower()
        if second not in OUTCOMES:
            errors.append(f"{where}: outcome '{r['outcome']}' must be one of {', '.join(OUTCOMES)}")
            continue
        if second != "success" and not r["failure_mode"]:
            errors.append(f"{where}: a '{second}' rescore needs a failure_mode")
            continue
        first = t.get("outcome", "").lower()
        if not first:
            errors.append(
                f"{where}: order {order} has no outcome in {trials_csv.name} yet; agreement needs both scores"
            )
            continue
        pairs.append(
            {
                "order": order,
                "experiment": r["experiment"],
                "video_ref": r["video_ref"],
                "first": first,
                "first_mode": _mode(first, t.get("failure_mode", "")),
                "second": second,
                "second_mode": _mode(second, r["failure_mode"]),
            }
        )
    if errors:
        fail(errors)
    return pairs, pending


def _summary_row(name: str, pairs: list[dict[str, str]]) -> list[object]:
    n = len(pairs)
    same = sum(p["first"] == p["second"] for p in pairs)
    kappa = cohen_kappa([(p["first"], p["second"]) for p in pairs])
    both_failed = [p for p in pairs if p["first"] != "success" and p["second"] != "success"]
    same_mode = sum(p["first_mode"] == p["second_mode"] for p in both_failed)
    return [
        name,
        n,
        f"{same}/{n}",
        pct(same / n),
        f"{kappa:.2f}" if kappa is not None else "undefined",
        f"{same_mode}/{len(both_failed)}" if both_failed else "–",
    ]


def _score(outcome: str, mode: str) -> str:
    return f"{outcome} ({mode})" if mode else outcome


def section(pairs: list[dict[str, str]], pending: int) -> list[str]:
    """Markdown lines for the 'Scorer agreement' section of RESULTS.md."""
    out = ["", "## Scorer agreement", ""]
    if pending:
        out += [f"**{pending} picked trials are not rescored yet.**", ""]
    if not pairs:
        return [*out, "No trial has both scores yet."]

    experiments = list(dict.fromkeys(p["experiment"] for p in pairs))
    rows = [_summary_row(e, [p for p in pairs if p["experiment"] == e]) for e in experiments]
    if len(experiments) > 1:
        rows.append(_summary_row("all", pairs))
    out += [
        "A second scorer rescored a random set of trials from the videos without seeing the first scores (D8).",
        "",
        md_table(
            [
                "Experiment",
                "Rescored",
                "Same outcome",
                "Agreement",
                "Cohen's kappa",
                "Same failure mode (both not success)",
            ],
            rows,
        ),
        "",
        "Kappa corrects the agreement for matches expected by chance; 1 is perfect, 0 is chance level. "
        "It is undefined when both scorers gave every trial the same outcome. With 10 trials per "
        "experiment it is a rough check of the rubric, not a precise estimate.",
        "",
        '"Same failure mode" looks only at trials neither scorer called a success, and compares the failure '
        "mode alone: `partial (missed_grasp)` and `fail (missed_grasp)` count as the same mode. That pair "
        'still counts as a different outcome under "Same outcome".',
    ]

    disagreements = [
        p
        for p in pairs
        if p["first"] != p["second"] or (p["first"] != "success" and p["first_mode"] != p["second_mode"])
    ]
    out += ["", "### Disagreements", ""]
    if not disagreements:
        out.append("None: both scorers gave every rescored trial the same outcome and failure mode.")
    else:
        out += [
            "Check each of these against the rubric in `docs/eval_protocol.md`.",
            "",
            md_table(
                ["Order", "Experiment", "Video", "First score (trials.csv)", "Rescore (rescore.csv)"],
                [
                    [
                        p["order"],
                        p["experiment"],
                        f"`{p['video_ref']}`",
                        _score(p["first"], p["first_mode"]),
                        _score(p["second"], p["second_mode"]),
                    ]
                    for p in disagreements
                ],
            ),
        ]
    return out
