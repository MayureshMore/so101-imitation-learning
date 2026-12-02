"""Tests for provenance in `report`, `train-record` and `rescore`. Run with: python -m unittest discover -s eval"""

import contextlib
import csv
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import evaltool  # noqa: E402
import rescore  # noqa: E402
import train_record  # noqa: E402

EVAL_DIR = Path(__file__).resolve().parent


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            evaltool.main([str(a) for a in argv])
        except SystemExit as e:
            code = e.code or 0
    return code, out.getvalue(), err.getvalue()


def head_commit():
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=EVAL_DIR, capture_output=True, encoding="utf-8", check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def write_trials(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=evaltool.TRIAL_FIELDS)
        w.writeheader()
        w.writerows(rows)


def trial_rows(experiment="quality", conditions=("clean50", "sloppy50"), per=20, scored=True, video=True, start=0):
    rows, order = [], start
    for cond in conditions:
        for t in range(1, per + 1):
            order += 1
            outcome = ("success", "partial", "fail")[t % 3] if scored else ""
            rows.append(
                {
                    "order": order,
                    "experiment": experiment,
                    "condition": cond,
                    "trial": t,
                    "spot": (t - 1) % 5 + 1,
                    "outcome": outcome,
                    "failure_mode": "missed_grasp" if outcome in ("partial", "fail") else "",
                    "duration_s": "9.5" if outcome == "success" else "",
                    "video_ref": f"eval_{experiment}_{cond}#{t - 1}" if video else "",
                    "notes": "",
                }
            )
    return rows


class TempDirTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        env = mock.patch.dict(os.environ, {"SOURCE_DATE_EPOCH": "0"})
        env.start()
        self.addCleanup(env.stop)

    def tearDown(self):
        self.tmp.cleanup()


class ProvenanceTest(TempDirTest):
    def test_helpers(self):
        self.assertEqual(common.utc_now(), "1970-01-01T00:00:00Z")
        f = self.dir / "x.csv"
        f.write_bytes(b"a,b\n1,2\n")
        self.assertEqual(common.sha256_file(f), hashlib.sha256(b"a,b\n1,2\n").hexdigest())
        self.assertEqual(common.git_commit(self.dir), ("unknown", False))  # a temp dir is not a git checkout
        self.assertEqual(common.git_commit()[0], head_commit())

    def test_report_records_commit_input_hash_and_date(self):
        trials = self.dir / "trials.csv"
        write_trials(trials, trial_rows())
        out = self.dir / "RESULTS.md"
        code, text, _ = run("report", trials, "--out", out)
        self.assertEqual(code, 0)
        self.assertEqual(out.read_text(encoding="utf-8"), text[:-1])  # stdout adds one newline
        self.assertIn(f"| Code commit | `{head_commit()}`", text)
        self.assertIn(f"| Input SHA-256 | `{hashlib.sha256(trials.read_bytes()).hexdigest()}` |", text)
        self.assertIn("| Generated (UTC) | 1970-01-01T00:00:00Z |", text)
        self.assertLess(text.index("Provenance"), text.index("## Summary"))


class TrainRecordTest(TempDirTest):
    def setUp(self):
        super().setUp()
        root = mock.patch.object(train_record, "REPO_ROOT", self.dir.resolve())  # the temp dir stands in for the repo
        root.start()
        self.addCleanup(root.stop)

    def args(self, **change):
        config = self.dir / "configs" / "act_clean50.json"
        config.parent.mkdir(exist_ok=True)
        config.write_text("{}", encoding="utf-8")
        a = {
            "--run": "act_clean50",
            "--config": config,
            "--seed": 1000,
            "--dataset": "org/so101_cube_to_bowl_clean",
            "--dataset-revision": "abc123",
            "--policy": "org/act_clean50",
            "--trackio-run": "mm-act_clean50-s1000",
            "--steps": 20000,
            "--ran-by": "MM",
            "--out": self.dir / "train" / "act_clean50.json",
        }
        a.update(change)
        return ["train-record", *[x for k, v in a.items() if v is not None for x in (k, v)]]

    def test_writes_every_field(self):
        code, out, err = run(*self.args(), "--extra", "seconds_per_1k_steps=412.5", "--extra", "gpu=T4")
        self.assertEqual(code, 0, err)
        record = json.loads((self.dir / "train" / "act_clean50.json").read_text(encoding="utf-8"))
        self.assertEqual(list(record), train_record.FIELDS)
        self.assertEqual(record["commit"], head_commit())
        self.assertEqual(record["date"], "1970-01-01T00:00:00Z")
        self.assertEqual(record["seed"], 1000)
        self.assertEqual(record["steps"], 20000)
        self.assertEqual(record["extra"], {"seconds_per_1k_steps": 412.5, "gpu": "T4"})
        self.assertEqual(record["config_path"], "configs/act_clean50.json")

    def test_config_path_is_relative_to_the_repo_root(self):
        argv = self.args(**{"--config": Path("act_clean50.json")})  # relative to the working directory below
        with contextlib.chdir(self.dir / "configs"):
            code, _, err = run(*argv)
        self.assertEqual(code, 0, err)
        record = json.loads((self.dir / "train" / "act_clean50.json").read_text(encoding="utf-8"))
        self.assertEqual(record["config_path"], "configs/act_clean50.json")

    def test_rejects_a_config_outside_the_repo(self):
        with tempfile.TemporaryDirectory() as elsewhere:
            config = Path(elsewhere) / "act_clean50.json"
            config.write_text("{}", encoding="utf-8")
            code, _, err = run(*self.args(**{"--config": config}))
        self.assertEqual(code, 1)
        self.assertIn("outside the repo", err)

    def test_rejects_numbers_json_cannot_store(self):
        for value in ("nan", "inf", "-Infinity"):
            code, _, err = run(*self.args(), "--extra", f"loss={value}")
            self.assertEqual(code, 1, value)
            self.assertIn("not a finite number", err)

    def test_does_not_overwrite_without_force(self):
        self.assertEqual(run(*self.args())[0], 0)
        code, _, err = run(*self.args())
        self.assertEqual(code, 1)
        self.assertIn("already exists", err)
        self.assertEqual(run(*self.args(), "--force")[0], 0)

    def test_rejects_bad_input(self):
        code, _, err = run(
            *self.args(**{"--ran-by": "XX", "--steps": 0, "--run": "../x", "--config": self.dir / "missing.json"})
        )
        self.assertEqual(code, 1)
        for text in ("--ran-by", "--steps", "--run", "does not exist"):
            self.assertIn(text, err)
        self.assertIn("key=value", run(*self.args(), "--extra", "novalue")[2])


class RepoRootTest(unittest.TestCase):
    def test_default_path_is_inside_the_repo(self):
        self.assertEqual(train_record.REPO_ROOT, EVAL_DIR.parent)


class RescoreTest(TempDirTest):
    def setUp(self):
        super().setUp()
        self.trials = self.dir / "trials.csv"
        self.out = self.dir / "rescore.csv"

    def picked(self):
        with self.out.open(newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def test_picks_ten_in_order_with_blank_scores(self):
        write_trials(self.trials, trial_rows())
        code, out, _ = run("rescore", self.trials, "--experiment", "quality", "--seed", "1", "--append", self.out)
        self.assertEqual(code, 0)
        rows = self.picked()
        self.assertEqual(len(rows), 10)
        orders = [int(r["order"]) for r in rows]
        self.assertEqual(orders, sorted(orders))
        self.assertEqual(len(set(orders)), 10)
        self.assertTrue(all(r["video_ref"].startswith("eval_quality_") for r in rows))
        self.assertTrue(all(r["outcome"] == r["failure_mode"] == r["notes"] == "" for r in rows))
        self.assertIn("Picked 10 of 40", out)

    def test_pick_ignores_scores_and_is_reproducible(self):
        scored = rescore.pick([{k: str(v) for k, v in r.items()} for r in trial_rows(scored=True)], 10, 7)
        unscored = rescore.pick([{k: str(v) for k, v in r.items()} for r in trial_rows(scored=False)], 10, 7)
        self.assertEqual([r["order"] for r in scored], [r["order"] for r in unscored])
        shuffled = list(reversed(trial_rows(scored=False)))
        again = rescore.pick([{k: str(v) for k, v in r.items()} for r in shuffled], 10, 7)
        self.assertEqual([r["order"] for r in again], [r["order"] for r in unscored])

    def test_refuses_before_every_trial_has_run(self):
        rows = trial_rows()
        rows[5]["video_ref"] = ""
        write_trials(self.trials, rows)
        code, _, err = run("rescore", self.trials, "--experiment", "quality", "--append", self.out)
        self.assertEqual(code, 1)
        self.assertIn("no video_ref yet (order 6)", err)
        self.assertFalse(self.out.exists())

    def test_one_set_per_experiment(self):
        gen = trial_rows("generalization", ("normal", "lighting", "bowl_moved"), start=40)
        write_trials(self.trials, trial_rows() + gen)
        self.assertEqual(run("rescore", self.trials, "--experiment", "quality", "--append", self.out)[0], 0)
        self.assertEqual(run("rescore", self.trials, "--experiment", "generalization", "--append", self.out)[0], 0)
        self.assertEqual([r["experiment"] for r in self.picked()], ["quality"] * 10 + ["generalization"] * 10)
        code, _, err = run("rescore", self.trials, "--experiment", "quality", "--append", self.out)
        self.assertEqual(code, 1)
        self.assertIn("already has a rescore set", err)

    def test_fewer_trials_than_count_picks_all(self):
        write_trials(self.trials, trial_rows(conditions=("clean50",), per=5))
        code, _, err = run("rescore", self.trials, "--experiment", "quality", "--append", self.out)
        self.assertEqual(code, 0)
        self.assertEqual(len(self.picked()), 5)
        self.assertIn("only 5 trials", err)


class EncodingTest(TempDirTest):
    """The arm laptop runs Windows, where files and pipes default to cp1252. Every command must use UTF-8."""

    # Runs `evaltool.py <command>` as a script, in a fresh Python with REPO_ROOT pointed at the temp dir.
    # -X warn_default_encoding (PEP 597) warns whenever a file or subprocess is opened without an encoding, and -W error
    # turns that into a failure, so this catches a Windows-only bug on any OS.
    CLI = (
        "import runpy, sys; from pathlib import Path; import train_record; "
        "train_record.REPO_ROOT = Path(sys.argv.pop(1)); sys.argv[0] = 'evaltool.py'; "
        "runpy.run_path('evaltool.py', run_name='__main__')"
    )

    def cli(self, *argv):
        command = [sys.executable, "-X", "warn_default_encoding", "-W", "error::EncodingWarning", "-c", self.CLI]
        return subprocess.run(
            [*command, str(self.dir.resolve()), *map(str, argv)],
            cwd=EVAL_DIR,
            capture_output=True,
            encoding="utf-8",
            env={**os.environ, "SOURCE_DATE_EPOCH": "0"},
        )

    def test_every_command_reads_and_writes_utf8(self):
        trials = self.dir / "trials.csv"
        rows = trial_rows()
        rows[0]["notes"] = "cube nudged → bowl edge"
        write_trials(trials, rows)
        log = self.dir / "recording_log.csv"
        with log.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=evaltool.LOG_FIELDS)
            w.writeheader()
            w.writerow({"dataset": "so101_cube_to_bowl_clean", "episode": 0, "spot": 1, "kept": "yes", "notes": "café"})
        config = self.dir / "configs" / "act_clean50.json"
        config.parent.mkdir()
        config.write_text("{}", encoding="utf-8")
        out = self.dir / "RESULTS.md"
        commands = [
            (
                "schedule",
                "--experiment",
                "quality",
                "--conditions",
                "clean50",
                "sloppy50",
                "--append",
                self.dir / "s.csv",
            ),
            ("report", trials, "--out", out),
            ("rescore", trials, "--experiment", "quality", "--append", self.dir / "rescore.csv"),
            ("demos", log),
            (
                "train-record",
                "--run",
                "act_clean50",
                "--config",
                config,
                "--seed",
                1000,
                "--dataset",
                "o/d",
                "--dataset-revision",
                "abc",
                "--policy",
                "o/p",
                "--trackio-run",
                "mm-act_clean50-s1000",
                "--steps",
                1,
                "--ran-by",
                "MM",
                "--out",
                self.dir / "train.json",
            ),
        ]
        for argv in commands:
            result = self.cli(*argv)
            self.assertEqual(result.returncode, 0, f"{argv[0]}: {result.stderr}")
        self.assertIn("≥", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
