"""Tests for the scorer-agreement section of `report` (D8). Run with: python -m unittest discover -s eval"""

import csv
import hashlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agreement  # noqa: E402
import rescore  # noqa: E402
from test_records import TempDirTest, run, trial_rows, write_trials  # noqa: E402


def write_rescore(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rescore.RESCORE_FIELDS)
        w.writeheader()
        w.writerows(rows)


def rescore_row(trial, outcome=None, mode=None):
    """A rescore row for `trial`, copying its scores unless outcome or mode are given."""
    outcome = trial["outcome"] if outcome is None else outcome
    if mode is None:
        mode = trial["failure_mode"] if outcome != "success" else ""
    return {
        "order": trial["order"],
        "experiment": trial["experiment"],
        "video_ref": trial["video_ref"],
        "outcome": outcome,
        "failure_mode": mode,
        "notes": "",
    }


class KappaTest(unittest.TestCase):
    def test_textbook_value(self):
        # 2x2 table [[20, 5], [10, 15]]: observed 0.70, chance 0.50, kappa 0.40.
        pairs = [("y", "y")] * 20 + [("y", "n")] * 5 + [("n", "y")] * 10 + [("n", "n")] * 15
        self.assertAlmostEqual(agreement.cohen_kappa(pairs), 0.4)

    def test_perfect_and_chance(self):
        self.assertEqual(agreement.cohen_kappa([("a", "a"), ("b", "b"), ("c", "c")]), 1.0)
        self.assertAlmostEqual(agreement.cohen_kappa([("a", "a"), ("a", "b"), ("b", "a"), ("b", "b")]), 0.0)

    def test_undefined(self):
        self.assertIsNone(agreement.cohen_kappa([]))
        self.assertIsNone(agreement.cohen_kappa([("success", "success")] * 10))


class ReportAgreementTest(TempDirTest):
    def setUp(self):
        super().setUp()
        self.trials_path = self.dir / "trials.csv"
        self.rescore_path = self.dir / "rescore.csv"
        self.trials = trial_rows()
        write_trials(self.trials_path, self.trials)

    def report(self, *extra):
        return run("report", self.trials_path, "--rescore", self.rescore_path, *extra)

    def test_agreement_kappa_and_disagreements(self):
        picked = [self.trials[i] for i in (0, 1, 2, 3, 4, 5, 20, 21, 22, 23)]
        rows = [rescore_row(t) for t in picked]
        # trial_rows() scores trial t as ("success", "partial", "fail")[t % 3], so picked[2] is a success.
        self.assertEqual(picked[2]["outcome"], "success")
        rows[2] = rescore_row(picked[2], outcome="partial", mode="dropped_cube")  # different outcome
        self.assertEqual(picked[0]["outcome"], "partial")
        rows[0] = rescore_row(picked[0], mode="hesitation")  # same outcome, different failure mode
        write_rescore(self.rescore_path, rows)

        code, text, err = self.report()
        self.assertEqual(code, 0, err)
        pairs = [(t["outcome"], r["outcome"]) for t, r in zip(picked, rows, strict=True)]
        kappa = agreement.cohen_kappa(pairs)
        self.assertIn(f"| quality | 10 | 9/10 | 90% | {kappa:.2f} |", text)
        self.assertIn("### Disagreements", text)
        self.assertIn(
            f"| {picked[2]['order']} | quality | `{picked[2]['video_ref']}` | success | partial (dropped_cube) |", text
        )
        self.assertIn(
            f"| {picked[0]['order']} | quality | `{picked[0]['video_ref']}` | partial (missed_grasp) | "
            "partial (hesitation) |",
            text,
        )
        self.assertIn(f"| Rescore SHA-256 | `{hashlib.sha256(self.rescore_path.read_bytes()).hexdigest()}` |", text)
        self.assertLess(text.index("## Comparisons"), text.index("## Scorer agreement"))

    def test_same_failure_mode_ignores_partial_vs_fail(self):
        picked = self.trials[:10]
        rows = [rescore_row(t) for t in picked]
        self.assertEqual(picked[0]["outcome"], "partial")
        rows[0] = rescore_row(picked[0], outcome="fail")  # same failure mode, different outcome
        write_rescore(self.rescore_path, rows)

        code, text, err = self.report()
        self.assertEqual(code, 0, err)
        both = sum(t["outcome"] != "success" for t in picked)
        self.assertIn("| quality | 10 | 9/10 | 90% |", text)
        self.assertIn(f"| {both}/{both} |", text)
        self.assertIn("`partial (missed_grasp)` and `fail (missed_grasp)` count as the same mode", text)

    def test_full_agreement_and_pending_rows(self):
        rows = [rescore_row(t) for t in self.trials[:6]]
        rows += [rescore_row(t, outcome="", mode="") for t in self.trials[6:10]]
        write_rescore(self.rescore_path, rows)
        code, text, err = self.report()
        self.assertEqual(code, 0, err)
        self.assertIn("**4 picked trials are not rescored yet.**", text)
        self.assertIn("| quality | 6 | 6/6 | 100% | 1.00 |", text)
        self.assertIn("None: both scorers gave every rescored trial", text)

    def test_one_row_per_experiment_and_overall(self):
        gen = trial_rows("generalization", ("normal", "lighting", "bowl_moved"), start=40)
        write_trials(self.trials_path, self.trials + gen)
        write_rescore(self.rescore_path, [rescore_row(t) for t in self.trials[:4] + gen[:6]])
        code, text, err = self.report()
        self.assertEqual(code, 0, err)
        self.assertIn("| quality | 4 |", text)
        self.assertIn("| generalization | 6 |", text)
        self.assertIn("| all | 10 | 10/10 | 100% |", text)

    def test_without_rescore_flag_the_section_is_absent(self):
        code, text, _ = run("report", self.trials_path)
        self.assertEqual(code, 0)
        self.assertNotIn("Scorer agreement", text)
        self.assertNotIn("Rescore SHA-256", text)

    def test_refuses_bad_or_mismatched_rows(self):
        unscored = dict(self.trials[3], outcome="", failure_mode="")
        write_trials(self.trials_path, self.trials[:3] + [unscored] + self.trials[4:])
        rows = [
            rescore_row(self.trials[0], outcome="great"),
            rescore_row(self.trials[1], outcome="fail", mode=""),
            dict(rescore_row(self.trials[2]), video_ref="eval_quality_clean50#99"),
            rescore_row(self.trials[3], outcome="success"),
            dict(rescore_row(self.trials[4]), order="999"),
        ]
        write_rescore(self.rescore_path, rows)
        code, _, err = self.report()
        self.assertEqual(code, 1)
        for text in (
            "outcome 'great'",
            "needs a failure_mode",
            "another trials file",
            "has no outcome in trials.csv yet",
            "order 999 is not in trials.csv",
        ):
            self.assertIn(text, err)

    def test_refuses_wrong_columns_or_empty_file(self):
        self.rescore_path.write_text("order,outcome\n1,success\n", encoding="utf-8")
        self.assertIn("expected", self.report()[2])
        self.rescore_path.write_text("", encoding="utf-8")
        self.assertIn("evaltool rescore", self.report()[2])


if __name__ == "__main__":
    unittest.main()
