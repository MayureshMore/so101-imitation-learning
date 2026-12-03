"""Tests for evaltool.py. Run with: python -m unittest discover eval"""

import contextlib
import csv
import io
import math
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaltool  # noqa: E402


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            evaltool.main(list(argv))
        except SystemExit as e:
            code = e.code or 0
    return code, out.getvalue(), err.getvalue()


class StatsTest(unittest.TestCase):
    def test_wilson_matches_hand_calculation(self):
        lo, hi = evaltool.wilson(14, 20)
        self.assertAlmostEqual(lo, 0.4810, places=3)
        self.assertAlmostEqual(hi, 0.8545, places=3)
        self.assertEqual(evaltool.wilson(0, 0), (0.0, 0.0))
        self.assertEqual(evaltool.wilson(20, 20)[1], 1.0)

    def test_fisher_exact(self):
        self.assertAlmostEqual(evaltool.fisher_exact(10, 0, 0, 10), 2 / math.comb(20, 10))
        self.assertAlmostEqual(evaltool.fisher_exact(14, 6, 9, 11), 0.2003, places=3)
        self.assertAlmostEqual(evaltool.fisher_exact(14, 6, 9, 11), evaltool.fisher_exact(9, 11, 14, 6))
        self.assertEqual(evaltool.fisher_exact(10, 10, 10, 10), 1.0)


class ScheduleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.csv = Path(self.tmp.name) / "trials.csv"

    def tearDown(self):
        self.tmp.cleanup()

    def rows(self):
        with self.csv.open(newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def test_balanced_and_counterbalanced(self):
        code, _, err = run(
            "schedule",
            "--experiment",
            "quality",
            "--conditions",
            "clean50",
            "sloppy50",
            "--seed",
            "1",
            "--append",
            str(self.csv),
        )
        self.assertEqual(code, 0, err)
        rows = self.rows()
        self.assertEqual(len(rows), 40)
        for cond in ("clean50", "sloppy50"):
            spots = Counter(r["spot"] for r in rows if r["condition"] == cond)
            self.assertEqual(spots, Counter({str(s): 4 for s in range(1, 6)}))
        firsts = [rows[i]["condition"] for i in range(0, 40, 10)]
        self.assertEqual(firsts, ["clean50", "sloppy50", "clean50", "sloppy50"])
        self.assertEqual([int(r["order"]) for r in rows], list(range(1, 41)))

    def test_append_continues_order_and_refuses_duplicates(self):
        run("schedule", "--experiment", "quality", "--conditions", "clean50", "--append", str(self.csv))
        code, _, _ = run("schedule", "--experiment", "data_scale", "--conditions", "clean10", "--append", str(self.csv))
        self.assertEqual(code, 0)
        self.assertEqual(int(self.rows()[-1]["order"]), 40)
        code, _, err = run("schedule", "--experiment", "quality", "--conditions", "clean50", "--append", str(self.csv))
        self.assertEqual(code, 1)
        self.assertIn("already has trials", err)

    def test_rejects_unbalanced_trial_count(self):
        code, _, err = run("schedule", "--experiment", "x", "--conditions", "a", "--trials", "18")
        self.assertEqual(code, 1)
        self.assertIn("not a multiple", err)


class ReportTest(unittest.TestCase):
    def write(self, rows):
        tmp = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="", encoding="utf-8")
        writer = csv.DictWriter(tmp, fieldnames=evaltool.TRIAL_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
        tmp.close()
        self.addCleanup(Path(tmp.name).unlink)
        return tmp.name

    def trial(self, cond, n, spot, outcome, mode=""):
        return {
            "order": n,
            "experiment": "quality",
            "condition": cond,
            "trial": n,
            "spot": spot,
            "outcome": outcome,
            "failure_mode": mode,
        }

    def test_report_tables(self):
        rows = [self.trial("clean50", i, i % 5 + 1, "success") for i in range(1, 15)]
        rows += [self.trial("clean50", i, i % 5 + 1, "fail", "missed_grasp") for i in range(15, 21)]
        rows += [self.trial("sloppy50", i, i % 5 + 1, "success") for i in range(1, 10)]
        rows += [self.trial("sloppy50", i, i % 5 + 1, "partial", "hesitation") for i in range(10, 21)]
        rows.append(
            {
                "order": 99,
                "experiment": "quality",
                "condition": "sloppy50",
                "trial": 99,
                "spot": 1,
                "outcome": "",
                "failure_mode": "",
            }
        )
        code, out, err = run("report", self.write(rows))
        self.assertEqual(code, 0, err)
        self.assertIn("| quality | clean50 | 20 | 14 | 0 | 6 | 70% (48%–85%) |", out)
        self.assertIn("| quality | clean50 | sloppy50 | 14/20 | 9/20 | +25 | 0.200 |", out)
        self.assertIn("1 scheduled trials are not scored yet", out)

    def test_failure_needs_mode(self):
        code, _, err = run("report", self.write([self.trial("clean50", 1, 1, "fail")]))
        self.assertEqual(code, 1)
        self.assertIn("needs a failure_mode", err)

    def test_bad_outcome(self):
        code, _, err = run("report", self.write([self.trial("clean50", 1, "S2", "won")]))
        self.assertEqual(code, 1)
        self.assertIn("must be one of", err)


class DemosTest(unittest.TestCase):
    def test_summary(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=evaltool.LOG_FIELDS)
            w.writeheader()
            for ep in range(10):
                w.writerow(
                    {
                        "dataset": "sloppy",
                        "episode": ep,
                        "spot": ep % 5 + 1,
                        "kept": "yes",
                        "flaws": "hesitation;regrasp" if ep < 3 else "uneven_speed",
                        "duration_s": 10 + ep,
                    }
                )
            w.writerow({"dataset": "sloppy", "spot": "S1", "kept": "redo", "notes": "knocked cube"})
        self.addCleanup(Path(f.name).unlink)
        code, out, err = run("demos", f.name)
        self.assertEqual(code, 0, err)
        self.assertIn("Kept episodes: **10**, re-recorded attempts: **1**", out)
        self.assertIn("| uneven_speed | 7 |", out)
        self.assertIn("| knocked cube | 1 |", out)


if __name__ == "__main__":
    unittest.main()
