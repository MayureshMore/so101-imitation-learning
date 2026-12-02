"""`model-card` subcommand: write a model's Hugging Face card from the files in results/ and configs/.

Owner: MM (model cards, #25). Every value comes from a committed file, never from memory:

  training rows    results/train/<run>.json (train-record) and the lerobot config it points to
  result rows      results/trials.csv, scored (Wilson interval as in `report`)
  agreement        results/rescore.csv (as in `report --rescore`)
  episode count    results/recording_log.csv (kept episodes of the training dataset)

Without --draft, a value that can't be found is an error. With --draft it becomes TODO(measure),
so a card can be previewed before the trials run. Never push a draft to the Hub.
docs/model_card.md shows the layout; this module writes the same sections.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

import agreement
from common import fail, pct, read_rows
from stats import load_trials, wilson

REPO_ROOT = Path(__file__).resolve().parents[1]
TODO = "TODO(measure)"
LEROBOT_COMMITS = {"v0.7.0": "410c095e"}  # D1


class Missing(Exception):
    """A value the card needs is not in the results files yet."""


class Card:
    """Collects values; in draft mode a missing value becomes TODO(measure) instead of an error."""

    def __init__(self, draft: bool) -> None:
        self.draft = draft
        self.missing: list[str] = []

    def get(self, what: str, fn):
        try:
            return fn()
        except Missing as e:
            self.missing.append(f"{what}: {e}")
            return None


def repo_url() -> str:
    try:
        url = subprocess.run(
            ["git", "remote", "get-url", "origin"], cwd=REPO_ROOT, capture_output=True, encoding="utf-8", check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""
    if url.startswith("git@github.com:"):
        url = "https://github.com/" + url.removeprefix("git@github.com:")
    return url.removesuffix(".git")


def load_record(path: Path) -> dict:
    if not path.exists():
        fail([f"{path} does not exist; write it with `evaltool train-record` after training"])
    return json.loads(path.read_text(encoding="utf-8"))


def load_config(record: dict) -> dict:
    path = REPO_ROOT / record["config_path"]
    if not path.exists():
        raise Missing(f"training config {record['config_path']} is not in the repo")
    return json.loads(path.read_text(encoding="utf-8"))


def cameras(config: dict) -> str:
    feats = config.get("policy", {}).get("input_features", {})
    cams = []
    for key, feat in feats.items():
        if key.startswith("observation.images."):
            shape = feat.get("shape", [])
            size = f" ({shape[2]}×{shape[1]})" if len(shape) == 3 else ""
            cams.append(f"`{key.removeprefix('observation.images.')}`{size}")
    if not cams:
        raise Missing("no observation.images.* input in the training config")
    return " + ".join(cams)


def episodes(log_csv: Path, dataset_repo_id: str) -> int:
    name = dataset_repo_id.split("/")[-1]
    _, rows = read_rows(log_csv)
    kept = [r for _, r in rows if r.get("dataset") == name and r.get("kept", "").lower() in ("yes", "y", "kept")]
    if not kept:
        raise Missing(f"no kept episodes of {name} in {log_csv.name}")
    return len(kept)


def scored(trials_csv: Path, experiment: str, condition: str | None = None) -> list[dict]:
    if not read_rows(trials_csv)[1]:
        raise Missing(f"{trials_csv.name} has no trials yet")
    trials, _, _ = load_trials(trials_csv)
    picked = [t for t in trials if t["experiment"] == experiment and condition in (None, t["condition"])]
    if not picked:
        what = f"{experiment} / {condition}" if condition else experiment
        raise Missing(f"no scored {what} trials in {trials_csv.name}")
    return picked


def rescore_pairs(trials_csv: Path, rescore_csv: Path, experiment: str) -> list[dict]:
    if not read_rows(rescore_csv)[1]:
        raise Missing(f"{rescore_csv.name} has no rows yet")
    pairs, _ = agreement.load_pairs(trials_csv, rescore_csv)
    pairs = [p for p in pairs if p["experiment"] == experiment]
    if not pairs:
        raise Missing(f"no rescored {experiment} trials in {rescore_csv.name}")
    return pairs


def outcome_counts(trials: list[dict]) -> tuple[int, int, int, int]:
    c = Counter(t["outcome"] for t in trials)
    return len(trials), c["success"], c["partial"], c["fail"]


def render(args: argparse.Namespace) -> tuple[str, list[str]]:
    card = Card(args.draft)
    rec = load_record(args.train_record)
    extra = rec.get("extra", {})
    model = rec["policy_repo_id"].split("/")[-1]

    config = card.get("config", lambda: load_config(rec))
    cams = card.get("cameras", lambda: cameras(config)) if config else None
    batch = (config or {}).get("batch_size") or extra.get("batch_size")
    n_eps = card.get("episodes", lambda: episodes(args.recording_log, rec["dataset_repo_id"]))
    trials = card.get("trials", lambda: scored(args.trials, args.experiment, args.condition))
    pairs = card.get("rescore", lambda: rescore_pairs(args.trials, args.rescore, args.experiment))
    gen = card.get("generalization", lambda: scored(args.trials, args.generalization)) if args.generalization else None

    def v(value, fmt=str) -> str:
        return TODO if value is None else fmt(value)

    if trials:
        n, k, partial, failed = outcome_counts(trials)
        lo, hi = wilson(k, n)
        spots = len({t["spot"] for t in trials})
        headline = f"**{k}/{n} successful trials ({pct(k / n)}, Wilson 95% CI {pct(lo)}–{pct(hi)})** on the real robot."
        per_spot = f"{n // spots} per cube spot" if n % spots == 0 else f"over {spots} cube spots"
        evaluation = f"{n} trials, {per_spot}, in randomised order"
        not_success = [t for t in trials if t["outcome"] != "success"]
        modes = Counter(t["mode"] for t in not_success)
        if modes:
            top = max(modes.values())
            tied = [f"`{m}`" for m in sorted(m for m, c in modes.items() if c == top)]  # every mode that ties
            names = tied[0] if len(tied) == 1 else ", ".join(tied[:-1]) + " and " + tied[-1]
            of = f"of the {len(not_success)} trials that were not a success"
            common_failure = f"{names} ({top} {of})" if len(tied) == 1 else f"{names}, tied with {top} each {of}"
        else:
            common_failure = "none; every trial was a success"
    else:
        n = k = partial = failed = None
        headline = f"**{TODO}** on the real robot."
        evaluation = f"{TODO} trials in randomised order"
        common_failure = TODO

    if pairs:
        same = sum(p["first"] == p["second"] for p in pairs)
        kappa = agreement.cohen_kappa([(p["first"], p["second"]) for p in pairs])
        kappa_text = f", Cohen's kappa {kappa:.2f}" if kappa is not None else ""
        rescore_line = (
            f"A second person rescored {len(pairs)} of the `{args.experiment}` trials without seeing the first "
            f"scores; they gave the same outcome on {same} of {len(pairs)}{kappa_text}."
        )
    else:
        rescore_line = f"A second person rescored trials without seeing the first scores; agreement: {TODO}."

    if not args.generalization:
        gen_line = "This model was not tested under changed conditions."
    elif gen:
        parts = []
        for cond in dict.fromkeys(t["condition"] for t in gen):
            gn, gk, _, _ = outcome_counts([t for t in gen if t["condition"] == cond])
            parts.append(f"`{cond}` {gk}/{gn} ({pct(gk / gn)})")
        gen_line = f"Success under the `{args.generalization}` conditions: {', '.join(parts)}."
    else:
        gen_line = f"Success under the `{args.generalization}` conditions: {TODO}."

    lerobot = extra.get("lerobot")
    lerobot_text = f"LeRobot {lerobot}" if lerobot else f"LeRobot {TODO}"
    if lerobot in LEROBOT_COMMITS:
        lerobot_text += f" (commit `{LEROBOT_COMMITS[lerobot]}`)"
    secs = extra.get("seconds_per_1k_steps")
    hardware = f"{extra.get('gpu', TODO)} GPU, " + (
        f"{secs / 60:.1f} min per 1k steps" if secs else f"{TODO} per 1k steps"
    )
    commit = f"`{rec['commit'][:12]}`" + (" (with uncommitted changes)" if rec.get("uncommitted_changes") else "")
    space = str(extra.get("trackio_space") or "none")
    curves = (
        "in a local Trackio database kept outside git (D2: no Space)"
        if space.startswith("none")
        else f"on the Trackio Space `{space}`"
    )
    dataset = rec["dataset_repo_id"]
    url = args.repo_url or repo_url() or TODO

    lines = [
        "---",
        "library_name: lerobot",
        "pipeline_tag: robotics",
        "tags: [lerobot, act, so101, imitation-learning]",
        f"datasets: [{dataset}]",
        "license: apache-2.0",
        "---",
        "",
        f"<!-- Written by `eval/evaltool.py model-card` from results/train/{rec['run']}.json and results/. "
        "Change the inputs and rerun it; don't edit this file by hand. -->",
        "",
        "# ACT policy: SO-101 cube to bowl",
        "",
        f"An ACT (Action Chunking Transformer) policy trained with LeRobot on {v(n_eps)} teleoperated demos.",
        "It picks a cube from one of 5 marked spots and drops it in a bowl.",
        "",
        "## Result",
        "",
        headline,
        "",
        "| Outcome | Trials |",
        "|---|---|",
        f"| Success | {v(k)} |",
        f"| Partial (grasped, but the task was not finished) | {v(partial)} |",
        f"| Fail | {v(failed)} |",
        "",
        f"Evaluation: {evaluation}, each scored from its video with a fixed rubric. {rescore_line} "
        f"Protocol, raw trial data and the provenance of every number: {url}.",
        "",
        "## Training",
        "",
        "| | |",
        "|---|---|",
        f"| Dataset | [{dataset}](https://huggingface.co/datasets/{dataset}) at revision "
        f"`{rec['dataset_revision'][:12]}`, {v(n_eps)} episodes, cameras {v(cams)} |",
        f"| Policy | ACT, {lerobot_text} |",
        f"| Steps / batch size | {rec['steps']} / {v(batch)} |",
        f"| Seed | {rec['seed']} (one training run per model) |",
        f"| Hardware | {hardware} |",
        f"| Trained by, date | {rec['ran_by']}, {rec['date'][:10]} |",
        f"| Code commit | {commit} (training record: `results/train/{rec['run']}.json`) |",
        f"| Training curves | Trackio run `{rec['trackio_run']}`, {curves} |",
        "",
        "## Use",
        "",
        "Run it with `lerobot-rollout`. The robot, camera names and resolution must match training. Record to "
        "your own dataset: without `--dataset.no_stamp`, LeRobot adds a timestamp to its name, so a rerun never "
        "writes into an earlier one.",
        "",
        "```bash",
        f"lerobot-rollout --strategy.type=episodic --policy.path={rec['policy_repo_id']} \\",
        "  --robot.type=so101_follower --robot.port=<port> --robot.id=<id> \\",
        '  --robot.cameras="<same camera names and resolution as training>" \\',
        f"  --dataset.repo_id=<your-org>/eval_{model} \\",
        f'  --dataset.num_episodes={v(n)} --dataset.single_task="Put the cube in the bowl"',
        "```",
        "",
        "## Limitations",
        "",
        "- Trained once, with one seed. Part of any difference from another model could be seed-to-seed variation.",
        f"- Trained on one scene: one table, fixed lighting, one cube, bowl in a fixed spot. {gen_line}",
        "- Camera names, resolution and placement must match training.",
        f"- Most common failure: {common_failure}. See the failure analysis in the GitHub repo.",
    ]
    return "\n".join(lines) + "\n", card.missing


def cmd_model_card(args: argparse.Namespace) -> None:
    text, missing = render(args)
    if missing and not args.draft:
        fail([*missing, "pass --draft to write the card with TODO(measure) in their place"])
    for m in missing:
        print(f"warning: {m}; wrote {TODO}", file=sys.stderr)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"wrote {args.out}", file=sys.stderr)
    else:
        print(text, end="")


def add_parser(sub: argparse._SubParsersAction) -> None:
    results = REPO_ROOT / "results"
    m = sub.add_parser("model-card", help="write a model's Hub card from results/")
    m.add_argument("train_record", type=Path, help="results/train/<run>.json for the model")
    m.add_argument("--experiment", required=True, help="experiment whose trials give the headline, e.g. quality")
    m.add_argument("--condition", required=True, help="this model's condition in it, e.g. clean50")
    m.add_argument("--generalization", help="experiment that tested this model under changed conditions")
    m.add_argument("--trials", type=Path, default=results / "trials.csv")
    m.add_argument("--rescore", type=Path, default=results / "rescore.csv")
    m.add_argument("--recording-log", type=Path, default=results / "recording_log.csv")
    m.add_argument("--repo-url", help="GitHub repo URL (default: the origin remote)")
    m.add_argument("--draft", action="store_true", help="write TODO(measure) for values not measured yet")
    m.add_argument("--out", type=Path, help="write the card here instead of printing it")
    m.set_defaults(func=cmd_model_card)
