"""Tests for `model-card` (#25). Run with: python -m unittest discover -s eval"""

import csv
import json
import subprocess
import sys
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import demos  # noqa: E402
import model_card  # noqa: E402
import stats  # noqa: E402
from test_agreement import rescore_row, write_rescore  # noqa: E402
from test_records import TempDirTest, run, trial_rows, write_trials  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]


def headings(text):
    """Markdown headings outside code blocks."""
    out, in_code = [], False
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        elif not in_code and line.startswith("#"):
            out.append(line)
    return out


class ModelCardTest(TempDirTest):
    def setUp(self):
        super().setUp()
        self.record = self.dir / "act_clean50.json"
        self.write_record()
        self.trials_path = self.dir / "trials.csv"
        self.rescore_path = self.dir / "rescore.csv"
        self.log_path = self.dir / "recording_log.csv"
        self.quality = trial_rows()
        self.gen = trial_rows("generalization", ("normal", "lighting", "bowl_moved"), start=40)
        write_trials(self.trials_path, self.quality + self.gen)
        write_rescore(self.rescore_path, [rescore_row(t) for t in self.quality[:10]])
        with self.log_path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=demos.LOG_FIELDS)
            w.writeheader()
            for ep in range(50):
                w.writerow({"dataset": "so101_cube_to_bowl_clean", "episode": ep, "spot": ep % 5 + 1, "kept": "yes"})
            w.writerow({"dataset": "so101_cube_to_bowl_clean", "spot": 1, "kept": "redo", "notes": "cube slid"})

    def write_record(self, **change):
        record = {
            "run": "act_clean50",
            "commit": "0123456789abcdef0123456789abcdef01234567",
            "uncommitted_changes": False,
            # A real config in the repo: trained on the `up` and `side` cameras at 640x480.
            "config_path": "configs/act_pipeline_test.json",
            "seed": 1000,
            "dataset_repo_id": "MSZ-Robotics/so101_cube_to_bowl_clean",
            "dataset_revision": "fedcba9876543210fedcba9876543210fedcba98",
            "policy_repo_id": "MSZ-Robotics/act_clean50",
            "trackio_run": "mm-act_clean50-s1000",
            "steps": 20000,
            "date": "2026-12-10T08:00:00Z",
            "ran_by": "MM",
            "extra": {"seconds_per_1k_steps": 575.5, "gpu": "Tesla T4", "lerobot": "v0.7.0"},
        }
        record.update(change)
        self.record.write_text(json.dumps(record), encoding="utf-8")

    def card(self, *extra):
        return run(
            "model-card",
            self.record,
            "--experiment",
            "quality",
            "--condition",
            "clean50",
            "--trials",
            self.trials_path,
            "--rescore",
            self.rescore_path,
            "--recording-log",
            self.log_path,
            "--repo-url",
            "https://github.com/example/so101",
            *extra,
        )

    def test_fills_every_value_from_the_results(self):
        code, text, err = self.card("--generalization", "generalization")
        self.assertEqual(code, 0, err)
        self.assertNotIn("TODO", text)
        self.assertNotIn(" X", text)
        # trial_rows() gives 6 successes, 7 partials and 7 fails per condition.
        lo, hi = stats.wilson(6, 20)
        self.assertIn(f"**6/20 successful trials (30%, Wilson 95% CI {lo * 100:.0f}%–{hi * 100:.0f}%)**", text)
        for row in ("| Success | 6 |", "| Fail | 7 |", "| Partial (grasped, but the task was not finished) | 7 |"):
            self.assertIn(row, text)
        self.assertIn("20 trials, 4 per cube spot", text)
        self.assertIn("rescored 10 of the `quality` trials", text)
        self.assertIn("same outcome on 10 of 10, Cohen's kappa 1.00", text)
        self.assertIn("trained with LeRobot on 50 teleoperated demos", text)
        self.assertIn("at revision `fedcba987654`, 50 episodes, cameras `up` (640×480) + `side` (640×480)", text)
        self.assertIn("| Policy | ACT, LeRobot v0.7.0 (commit `410c095e`) |", text)
        self.assertIn("| Steps / batch size | 20000 / 8 |", text)
        self.assertIn("| Hardware | Tesla T4 GPU, 9.6 min per 1k steps |", text)
        self.assertIn("| Code commit | `0123456789ab` (training record: `results/train/act_clean50.json`) |", text)
        self.assertIn("--dataset.repo_id=<your-org>/eval_act_clean50 \\", text)
        self.assertNotIn("MSZ-Robotics/eval_", text)  # never point a public card at our trial datasets
        self.assertNotIn("--dataset.no_stamp=true", text)  # a stamped name can't collide with an earlier run
        self.assertIn("| Training curves | Trackio run `mm-act_clean50-s1000`, in a local Trackio database", text)
        self.assertIn("`normal` 6/20 (30%), `lighting` 6/20 (30%), `bowl_moved` 6/20 (30%)", text)
        self.assertIn("Most common failure: `missed_grasp` (14 of the 14 trials that were not a success)", text)
        self.assertIn("https://github.com/example/so101", text)

    def test_lists_every_tied_failure_mode(self):
        rows = [dict(r) for r in self.quality]
        not_success = [r for r in rows if r["condition"] == "clean50" and r["outcome"] != "success"]
        for r in not_success[::2]:
            r["failure_mode"] = "dropped_cube"
        write_trials(self.trials_path, rows + self.gen)
        code, text, err = self.card()
        self.assertEqual(code, 0, err)
        self.assertIn(
            "Most common failure: `dropped_cube` and `missed_grasp`, tied with 7 each of the 14 trials that were not "
            "a success",
            text,
        )

    def test_training_curves_row(self):
        for space, expected in [
            (None, "in a local Trackio database kept outside git (D2: no Space)"),
            ("none (D2)", "in a local Trackio database kept outside git (D2: no Space)"),
            ("none (Space creation refused: HTTP 402)", "in a local Trackio database kept outside git (D2: no Space)"),
            ("MSZ-Robotics/so101-training", "on the Trackio Space `MSZ-Robotics/so101-training`"),
        ]:
            extra = {"seconds_per_1k_steps": 575.5, "gpu": "Tesla T4", "lerobot": "v0.7.0"}
            if space is not None:
                extra["trackio_space"] = space
            self.write_record(extra=extra)
            code, text, err = self.card()
            self.assertEqual(code, 0, err)
            self.assertIn(f"| Training curves | Trackio run `mm-act_clean50-s1000`, {expected} |", text)

    def test_layout_matches_the_template(self):
        code, text, err = self.card()
        self.assertEqual(code, 0, err)
        self.assertEqual(headings(text), headings((REPO_ROOT / "docs" / "model_card.md").read_text(encoding="utf-8")))

    def test_without_generalization_says_so(self):
        code, text, _ = self.card()
        self.assertEqual(code, 0)
        self.assertIn("This model was not tested under changed conditions.", text)

    def test_missing_values_are_errors_unless_draft(self):
        write_trials(self.trials_path, [])
        self.rescore_path.write_text("", encoding="utf-8")
        self.write_record(config_path="configs/does_not_exist.json")
        code, _, err = self.card()
        self.assertEqual(code, 1)
        for text in ("trials", "rescore", "training config", "--draft"):
            self.assertIn(text, err)

        out = self.dir / "cards" / "act_clean50.md"
        code, _, err = self.card("--draft", "--out", out)
        self.assertEqual(code, 0, err)
        text = out.read_text(encoding="utf-8")
        self.assertIn("**TODO(measure)** on the real robot", text)
        self.assertIn("| Success | TODO(measure) |", text)
        self.assertIn("agreement: TODO(measure)", text)
        self.assertIn("| Steps / batch size | 20000 / TODO(measure) |", text)
        self.assertIn("warning:", err)

    def test_missing_train_record_is_always_an_error(self):
        self.record.unlink()
        code, _, err = self.card("--draft")
        self.assertEqual(code, 1)
        self.assertIn("train-record", err)

    def test_flags_uncommitted_training_code(self):
        self.write_record(uncommitted_changes=True)
        self.assertIn("(with uncommitted changes)", self.card()[1])

    def test_repo_url_from_the_origin_remote(self):
        for remote in ("git@github.com:org/so101.git", "https://github.com/org/so101.git"):
            done = subprocess.CompletedProcess([], 0, stdout=remote + "\n")
            with mock.patch.object(model_card.subprocess, "run", return_value=done):
                self.assertEqual(model_card.repo_url(), "https://github.com/org/so101")
        with mock.patch.object(model_card.subprocess, "run", side_effect=OSError):
            self.assertEqual(model_card.repo_url(), "")


if __name__ == "__main__":
    import unittest

    unittest.main()
