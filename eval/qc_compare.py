"""`qc-compare` subcommand: P2's QC scan flags against the flaws tagged in results/recording_log.csv.

Owner: MM (running P2's QC tool on P1 data, #19). The scan CSVs are `demo-qc scan <repo_id>` output,
saved unchanged in results/qc/<dataset>.csv. Their columns are fixed by robot-demo-qc/README.md
("Scan CSV schema"); P2 may append columns at the end, so only the first ones are checked.

The comparison answers two questions: which checks fire on which deliberate flaws (SOP section 7),
and how often checks fire on episodes with no deliberate flaw. Check names are read from the
`flags` column, so nothing here depends on what P2 calls its checks.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from common import fail, git_commit, is_kept, md_table, read_rows, sha256_file, utc_now

# robot-demo-qc/README.md, "Scan CSV schema (interface contract)", in order.
SCAN_FIELDS = [
    "dataset",
    "episode_index",
    "task",
    "source",
    "length_s",
    "idle_share",
    "idle_max_pause_s",
    "jerk",
    "regrasps",
    "length_z",
    "camera_frozen",
    "camera_dark",
    "tracking_err",
    "joint_limit_share",
    "flags",
    "worst_t_sec",
    "judge_setup",
    "judge_verdict",
    "judge_reason",
    "label",
    "scanned_at",
    "tool_commit",
]
# docs/SOP.md section 7.
FLAW_TAGS = ("hesitation", "regrasp", "uneven_speed", "approach_angle", "path_detour")
# P2's scan appends one `t_<check>` column per check it ran (the check's worst moment). They are
# not part of the contract, so they are optional here; when present they name every check that
# ran, including ones that never fired.
CHECK_TIME_PREFIX = "t_"


def _split(value: str) -> set[str]:
    return {part.strip() for part in value.split(";") if part.strip()}


def load_log(path: Path) -> tuple[dict[tuple[str, int], set[str]], list[str]]:
    """Kept episodes in the recording log: {(dataset, episode): flaw tags}, plus warnings."""
    header, raw = read_rows(path)
    if not raw:
        fail([f"{path} has no rows yet"])
    missing = [f for f in ("dataset", "episode", "kept", "flaws") if f not in header]
    if missing:
        fail([f"{path} is missing column(s): {', '.join(missing)}"])
    episodes, errors, warnings = {}, [], []
    for line, r in raw:
        if not is_kept(r["kept"]):
            continue
        where = f"{path.name}:{line}"
        if not r["episode"].isdigit():
            errors.append(f"{where}: kept episode needs an episode index, got '{r['episode']}'")
            continue
        key = (r["dataset"], int(r["episode"]))
        if key in episodes:
            errors.append(f"{where}: {key[0]} episode {key[1]} is listed as kept twice")
            continue
        tags = _split(r["flaws"])
        for tag in sorted(tags - set(FLAW_TAGS)):
            warnings.append(f"{where}: flaw tag '{tag}' is not in SOP section 7")
        episodes[key] = tags
    if errors:
        fail(errors)
    return episodes, warnings


def load_scan(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    """Return (header, rows) of one scan CSV."""
    header, raw = read_rows(path)
    if not raw:
        fail([f"{path} has no rows"])
    if header[: len(SCAN_FIELDS)] != SCAN_FIELDS:
        fail(
            [
                f"{path} does not follow the scan CSV schema in robot-demo-qc/README.md: "
                f"expected the columns to start with {SCAN_FIELDS}, got {header}"
            ]
        )
    return header, [r for _, r in raw]


def compare(log_csv: Path, scan_csvs: list[Path]) -> tuple[str, list[str]]:
    log, warnings = load_log(log_csv)
    errors: list[str] = []
    flags: dict[tuple[str, int], set[str]] = {}
    tool_commits: set[str] = set()
    profiles: set[str] = set()
    ran: set[str] = set()  # checks named by the appended t_<check> columns
    every_scan_lists_checks = True
    for path in scan_csvs:
        header, scan_rows = load_scan(path)
        listed = {c[len(CHECK_TIME_PREFIX) :] for c in header[len(SCAN_FIELDS) :] if c.startswith(CHECK_TIME_PREFIX)}
        ran |= listed
        every_scan_lists_checks &= bool(listed)
        for r in scan_rows:
            name = r["dataset"].split("/")[-1]
            if not r["episode_index"].isdigit():
                errors.append(f"{path.name}: episode_index '{r['episode_index']}' is not a whole number")
                continue
            key = (name, int(r["episode_index"]))
            if key in flags:
                errors.append(f"{path.name}: {name} episode {key[1]} is scanned twice")
                continue
            flags[key] = _split(r["flags"])
            if r["tool_commit"]:
                tool_commits.add(r["tool_commit"])
            if r.get("profile"):
                profiles.add(r["profile"])

    datasets = sorted({d for d, _ in flags})
    expected = {k for k in log if k[0] in datasets}
    for d, ep in sorted(set(flags) - expected):
        errors.append(f"the scan has {d} episode {ep}, but {log_csv.name} doesn't list it as kept")
    for d, ep in sorted(expected - set(flags)):
        errors.append(f"{d} episode {ep} is kept in {log_csv.name} but missing from the scan")
    if errors:
        fail(errors)

    checks = sorted(ran.union(*flags.values()))
    columns = [*checks, "any check"]

    def cells(keys: list[tuple[str, int]]) -> list[str]:
        n = len(keys)
        per_check = [f"{sum(c in flags[k] for k in keys)}/{n}" for c in checks]
        return [*per_check, f"{sum(bool(flags[k]) for k in keys)}/{n}"]

    per_dataset = []
    for d in datasets:
        keys = [k for k in flags if k[0] == d]
        per_dataset.append([d, len(keys), f"{sum(bool(flags[k]) for k in keys)}/{len(keys)}"])

    commit, dirty = git_commit()
    provenance = [["Code commit", f"`{commit}`" + (" (with uncommitted changes)" if dirty else "")]]
    for path in [log_csv, *scan_csvs]:
        provenance.append([f"`{path.as_posix()}`", f"SHA-256 `{sha256_file(path)}`"])
    provenance += [
        ["P2 tool commit", ", ".join(f"`{c}`" for c in sorted(tool_commits)) or "not recorded in the scan"],
        # The flags depend on the thresholds in this profile, so the same tool commit with another
        # profile gives different flags.
        ["P2 threshold profile", ", ".join(f"`{p}`" for p in sorted(profiles)) or "not recorded in the scan"],
        ["Generated (UTC)", utc_now()],
    ]
    out = [
        "# QC scan vs. recorded flaws",
        "",
        "Generated by `eval/evaltool.py qc-compare`. The scan is P2's `demo-qc scan` output, unchanged; the "
        "flaw tags are the ones written in the recording log while recording (SOP section 7).",
        "",
        md_table(["Provenance", ""], provenance),
        "",
        "## Flagged episodes per dataset",
        "",
        md_table(["Dataset", "Episodes", "Flagged by any check"], per_dataset),
    ]

    rows = []
    for d in datasets:
        untagged = sorted(k for k in flags if k[0] == d and not log[k])
        if untagged:
            rows.append([f"no flaw tag ({d})", *cells(untagged)])
    present = {t for k in flags for t in log[k]}
    tags = [t for t in FLAW_TAGS if t in present] + sorted(present - set(FLAW_TAGS))
    for tag in tags:
        rows.append([f"`{tag}`", *cells(sorted(k for k in flags if tag in log[k]))])
    out += [
        "",
        "## Which checks fire on which flaws",
        "",
        md_table(["Episodes", *[f"`{c}`" if c != "any check" else c for c in columns]], rows),
        "",
        "Each cell is flagged episodes / episodes in that row. An episode with several flaw tags counts in "
        "each of their rows. The `no flaw tag` rows show how often checks fire on episodes recorded without "
        "a deliberate flaw.",
        "",
        "Every check the scan ran has a column, including checks that never fired."
        if every_scan_lists_checks
        else "Only checks that fired at least once have a column: a scan without its `t_<check>` columns "
        "doesn't say which other checks ran.",
    ]

    missed = sorted(k for k in flags if log[k] and not flags[k])
    false_flags = sorted(k for k in flags if not log[k] and flags[k])
    missed_rows = [[d, ep, "; ".join(sorted(log[(d, ep)]))] for d, ep in missed]
    flagged_rows = [[d, ep, "; ".join(sorted(flags[(d, ep)]))] for d, ep in false_flags]
    out += ["", "## Tagged episodes no check flagged", ""]
    out.append(md_table(["Dataset", "Episode", "Flaw tags"], missed_rows) if missed_rows else "None.")
    out += ["", "## Untagged episodes a check flagged", ""]
    out.append(md_table(["Dataset", "Episode", "Checks"], flagged_rows) if flagged_rows else "None.")
    return "\n".join(out) + "\n", warnings


def cmd_qc_compare(args: argparse.Namespace) -> None:
    text, warnings = compare(args.log_csv, args.scan_csvs)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"wrote {args.out}", file=sys.stderr)
    else:
        print(text, end="")


def add_parser(sub: argparse._SubParsersAction) -> None:
    q = sub.add_parser("qc-compare", help="compare P2's QC scan flags with the recorded flaw tags")
    q.add_argument("log_csv", type=Path, help="results/recording_log.csv")
    q.add_argument("scan_csvs", type=Path, nargs="+", help="results/qc/<dataset>.csv, one per dataset")
    q.add_argument("--out", type=Path, help="write the comparison here, e.g. results/qc/compare.md")
    q.set_defaults(func=cmd_qc_compare)
