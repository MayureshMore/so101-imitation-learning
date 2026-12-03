"""Tests for `qc-compare` (#19). Run with: python -m unittest discover -s eval"""

import csv
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import demos  # noqa: E402
import qc_compare  # noqa: E402
from test_records import TempDirTest, run  # noqa: E402

ORG = "MSZ-Robotics"
CLEAN, SLOPPY = "so101_cube_to_bowl_clean", "so101_cube_to_bowl_sloppy"
SLOPPY_TAGS = {
    0: "hesitation",
    1: "hesitation",
    2: "hesitation",
    3: "hesitation",
    4: "regrasp",
    5: "regrasp",
    6: "regrasp",
    7: "hesitation;regrasp",
    8: "approach_angle",
    9: "approach_angle",
}
SLOPPY_FLAGS = {0: "idle", 1: "idle", 2: "idle", 3: "idle", 4: "regrasps", 5: "regrasps", 7: "idle;regrasps"}
CLEAN_FLAGS = {2: "jerk"}


def write_log(path, extra=()):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=demos.LOG_FIELDS)
        w.writeheader()
        for ep in range(10):
            w.writerow({"dataset": CLEAN, "episode": ep, "spot": ep % 5 + 1, "kept": "yes", "flaws": ""})
        w.writerow({"dataset": SLOPPY, "episode": "", "spot": 1, "kept": "redo", "notes": "cube slid"})
        for ep, tags in SLOPPY_TAGS.items():
            w.writerow({"dataset": SLOPPY, "episode": ep, "spot": ep % 5 + 1, "kept": "yes", "flaws": tags})
        for row in extra:
            w.writerow(row)


def write_scan(path, dataset, flags, episodes=range(10), header=None, extra=None):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header or [*qc_compare.SCAN_FIELDS, "appended_later"])
        w.writeheader()
        for ep in episodes:
            row = dict.fromkeys(w.fieldnames, "")
            row.update(
                {
                    "dataset": f"{ORG}/{dataset}",
                    "episode_index": ep,
                    "source": "human",
                    "flags": flags.get(ep, ""),
                    "tool_commit": "abc1234",
                    **(extra or {}),
                }
            )
            w.writerow({k: v for k, v in row.items() if k in w.fieldnames})


# The columns P2's scan appends after the contract: one t_<check> per check it ran, and the profile.
P2_APPENDED = ["n_flags", "t_idle", "t_jerk", "t_regrasps", "t_camera", "profile"]


class QcCompareTest(TempDirTest):
    def setUp(self):
        super().setUp()
        self.log = self.dir / "recording_log.csv"
        self.clean = self.dir / f"{CLEAN}.csv"
        self.sloppy = self.dir / f"{SLOPPY}.csv"
        write_log(self.log)
        write_scan(self.clean, CLEAN, CLEAN_FLAGS)
        write_scan(self.sloppy, SLOPPY, SLOPPY_FLAGS)

    def compare(self, *extra):
        return run("qc-compare", self.log, self.clean, self.sloppy, *extra)

    def test_cross_tab_of_checks_and_flaws(self):
        out = self.dir / "qc" / "compare.md"
        code, _, err = self.compare("--out", out)
        self.assertEqual(code, 0, err)
        text = out.read_text(encoding="utf-8")
        self.assertIn("| Episodes | `idle` | `jerk` | `regrasps` | any check |", text)
        self.assertIn(f"| no flaw tag ({CLEAN}) | 0/10 | 1/10 | 0/10 | 1/10 |", text)
        self.assertIn("| `hesitation` | 5/5 | 0/5 | 1/5 | 5/5 |", text)
        self.assertIn("| `regrasp` | 1/4 | 0/4 | 3/4 | 3/4 |", text)
        self.assertIn("| `approach_angle` | 0/2 | 0/2 | 0/2 | 0/2 |", text)
        # Tags appear in SOP order, not alphabetically.
        self.assertLess(text.index("| `hesitation` |"), text.index("| `approach_angle` |"))
        self.assertIn(f"| {CLEAN} | 10 | 1/10 |", text)
        self.assertIn(f"| {SLOPPY} | 10 | 7/10 |", text)

    def test_checks_that_never_fired_still_get_a_column(self):
        header = [*qc_compare.SCAN_FIELDS, *P2_APPENDED]
        write_scan(self.clean, CLEAN, CLEAN_FLAGS, header=header)
        write_scan(self.sloppy, SLOPPY, SLOPPY_FLAGS, header=header)
        code, text, err = self.compare()
        self.assertEqual(code, 0, err)
        # `camera` ran (t_camera) but never fired.
        self.assertIn("| Episodes | `camera` | `idle` | `jerk` | `regrasps` | any check |", text)
        self.assertIn("| `hesitation` | 0/5 | 5/5 | 0/5 | 1/5 | 5/5 |", text)
        self.assertIn("including checks that never fired", text)

    def test_says_when_unfired_checks_may_be_missing(self):
        # The default test scans have no t_<check> columns.
        code, text, _ = self.compare()
        self.assertEqual(code, 0)
        self.assertIn("Only checks that fired at least once have a column", text)

    def test_records_the_threshold_profile(self):
        header = [*qc_compare.SCAN_FIELDS, *P2_APPENDED]
        write_scan(self.clean, CLEAN, CLEAN_FLAGS, header=header, extra={"profile": "so101_p1"})
        write_scan(self.sloppy, SLOPPY, SLOPPY_FLAGS, header=header, extra={"profile": "so101_p1"})
        code, text, err = self.compare()
        self.assertEqual(code, 0, err)
        self.assertIn("| P2 threshold profile | `so101_p1` |", text)
        # Without the column the report says so instead of leaving it out.
        write_scan(self.clean, CLEAN, CLEAN_FLAGS)
        write_scan(self.sloppy, SLOPPY, SLOPPY_FLAGS)
        self.assertIn("| P2 threshold profile | not recorded in the scan |", self.compare()[1])

    def test_kept_means_the_same_in_every_command(self):
        import common
        import model_card

        for value in ("yes", "YES", " y ", "true", "1", "kept"):
            self.assertTrue(common.is_kept(value), value)
        for value in ("redo", "no", "", "0"):
            self.assertFalse(common.is_kept(value), value)
        # A log that spells "kept" as "true" counts the same in qc-compare and model-card.
        log = self.dir / "true_log.csv"
        with log.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=demos.LOG_FIELDS)
            w.writeheader()
            for ep in range(10):
                w.writerow({"dataset": CLEAN, "episode": ep, "spot": ep % 5 + 1, "kept": "true", "flaws": ""})
        self.assertEqual(model_card.episodes(log, f"{ORG}/{CLEAN}"), 10)
        self.assertEqual(len(qc_compare.load_log(log)[0]), 10)

    def test_lists_misses_and_flags_without_a_tag(self):
        code, text, _ = self.compare()
        self.assertEqual(code, 0)
        missed = text[text.index("## Tagged episodes no check flagged") : text.index("## Untagged")]
        for ep, tags in ((6, "regrasp"), (8, "approach_angle"), (9, "approach_angle")):
            self.assertIn(f"| {SLOPPY} | {ep} | {tags} |", missed)
        self.assertIn(f"| {CLEAN} | 2 | jerk |", text[text.index("## Untagged") :])

    def test_provenance(self):
        code, text, _ = self.compare()
        self.assertEqual(code, 0)
        for path in (self.log, self.clean, self.sloppy):
            self.assertIn(f"SHA-256 `{hashlib.sha256(path.read_bytes()).hexdigest()}`", text)
        self.assertIn("| P2 tool commit | `abc1234` |", text)
        self.assertIn("| Generated (UTC) | 1970-01-01T00:00:00Z |", text)

    def test_episodes_must_match_the_log(self):
        write_scan(self.sloppy, SLOPPY, SLOPPY_FLAGS, episodes=[*range(1, 10), 12])
        code, _, err = self.compare()
        self.assertEqual(code, 1)
        self.assertIn(f"the scan has {SLOPPY} episode 12", err)
        self.assertIn(f"{SLOPPY} episode 0 is kept", err)

    def test_other_datasets_in_the_log_are_ignored(self):
        practice = {"dataset": "so101_cube_to_bowl_practice", "episode": 0, "spot": 1, "kept": "yes"}
        write_log(self.log, extra=[practice])
        self.assertEqual(self.compare()[0], 0)

    def test_refuses_a_scan_that_breaks_the_schema(self):
        write_scan(self.clean, CLEAN, CLEAN_FLAGS, header=["dataset", "episode_index", "flags", "tool_commit"])
        code, _, err = self.compare()
        self.assertEqual(code, 1)
        self.assertIn("robot-demo-qc/README.md", err)

    def test_refuses_duplicates_and_warns_on_unknown_tags(self):
        dup = {"dataset": CLEAN, "episode": 3, "spot": 4, "kept": "yes"}
        write_log(self.log, extra=[dup])
        self.assertIn("listed as kept twice", self.compare()[2])
        odd = {"dataset": SLOPPY, "episode": 10, "spot": 1, "kept": "yes", "flaws": "wobble"}
        write_log(self.log, extra=[odd])
        write_scan(self.sloppy, SLOPPY, SLOPPY_FLAGS, episodes=range(11))
        code, text, err = self.compare()
        self.assertEqual(code, 0, err)
        self.assertIn("flaw tag 'wobble' is not in SOP section 7", err)
        self.assertIn("| `wobble` |", text)


if __name__ == "__main__":
    import unittest

    unittest.main()
