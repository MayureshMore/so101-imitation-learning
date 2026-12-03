"""`train-record` subcommand: write results/train/<run>.json, the provenance record of one training run.

Owner: MM (training pipeline). Fields are fixed in docs/plan.md, section 5.2. The commit and date are
filled in automatically; everything else comes from the command line, so nothing is guessed.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

from common import fail, git_commit, utc_now

REPO_ROOT = Path(__file__).resolve().parents[1]
TEAM = ("MM", "ZP", "SP")
FIELDS = [
    "run",
    "commit",
    "uncommitted_changes",
    "config_path",
    "seed",
    "dataset_repo_id",
    "dataset_revision",
    "policy_repo_id",
    "trackio_run",
    "steps",
    "date",
    "ran_by",
    "extra",
]
RUN_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")


def parse_extra(items: list[str]) -> dict[str, int | float | str]:
    """Turn ['seconds_per_1k_steps=412.5', 'gpu=T4'] into {'seconds_per_1k_steps': 412.5, 'gpu': 'T4'}."""
    extra: dict[str, int | float | str] = {}
    for item in items:
        key, sep, value = item.partition("=")
        if not sep or not key.strip():
            fail([f"--extra '{item}' must look like key=value"])
        for cast in (int, float):
            try:
                number = cast(value)
            except ValueError:
                continue
            if not math.isfinite(number):  # JSON has no NaN or Infinity
                fail([f"--extra '{item}' is not a finite number"])
            extra[key.strip()] = number
            break
        else:
            extra[key.strip()] = value
    return extra


def build_record(args: argparse.Namespace) -> dict[str, object]:
    errors = []
    if not RUN_NAME.fullmatch(args.run):
        errors.append(f"--run '{args.run}' may only use letters, digits, '_', '.' and '-'")
    if args.steps <= 0:
        errors.append(f"--steps must be positive, got {args.steps}")
    if args.ran_by not in TEAM:
        errors.append(f"--ran-by must be one of {', '.join(TEAM)}")
    config = args.config.resolve()
    if not config.exists():
        errors.append(f"--config {args.config} does not exist; commit the training config first")
    elif not config.is_relative_to(REPO_ROOT):
        errors.append(f"--config {args.config} is outside the repo ({REPO_ROOT}); commit it to configs/ first")
    for name in ("dataset", "dataset_revision", "policy", "trackio_run"):
        if not getattr(args, name).strip():
            errors.append(f"--{name.replace('_', '-')} is empty")
    if errors:
        fail(errors)

    commit, dirty = git_commit()
    record = {
        "run": args.run,
        "commit": commit,
        "uncommitted_changes": dirty,
        "config_path": config.relative_to(REPO_ROOT).as_posix(),  # the same from any working directory
        "seed": args.seed,
        "dataset_repo_id": args.dataset,
        "dataset_revision": args.dataset_revision,
        "policy_repo_id": args.policy,
        "trackio_run": args.trackio_run,
        "steps": args.steps,
        "date": utc_now(),
        "ran_by": args.ran_by,
        "extra": parse_extra(args.extra),
    }
    return record


def cmd_train_record(args: argparse.Namespace) -> None:
    record = build_record(args)
    out = args.out or REPO_ROOT / "results" / "train" / f"{args.run}.json"
    if out.exists() and not args.force:
        fail([f"{out} already exists. Records are not overwritten; use a new --run name or pass --force."])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out}")
    if record["uncommitted_changes"]:
        print("warning: the code has uncommitted changes, so this commit SHA does not fully describe it")


def add_parser(sub: argparse._SubParsersAction) -> None:
    t = sub.add_parser("train-record", help="write results/train/<run>.json for one training run")
    t.add_argument("--run", required=True, help="run name, e.g. act_clean50; also the file name")
    t.add_argument("--config", type=Path, required=True, help="training config committed to the repo")
    t.add_argument("--seed", type=int, required=True)
    t.add_argument("--dataset", required=True, help="dataset repo ID, e.g. <hf-org>/so101_cube_to_bowl_clean")
    t.add_argument("--dataset-revision", required=True, help="dataset commit hash on the Hub")
    t.add_argument("--policy", required=True, help="model repo ID, e.g. <hf-org>/act_clean50")
    t.add_argument("--trackio-run", required=True, help="run name in Trackio, e.g. mm-act_clean50-s1000")
    t.add_argument("--steps", type=int, required=True, help="training steps")
    t.add_argument("--ran-by", required=True, help="initials of who ran the training: MM, ZP or SP")
    t.add_argument("--extra", action="append", default=[], metavar="KEY=VALUE", help="extra measured value")
    t.add_argument("--out", type=Path, help="default: results/train/<run>.json in this repo")
    t.add_argument("--force", action="store_true", help="overwrite an existing record")
    t.set_defaults(func=cmd_train_record)
