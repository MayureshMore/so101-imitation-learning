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

# Command-line entry point only. Each subcommand lives in its owner's module:
#   schedule.py  SP (trial protocol, trials.csv schema)
#   stats.py     MM (report, Wilson interval, Fisher exact test)
#   demos.py     ZP (recording log summary)
#   common.py    shared helpers
from __future__ import annotations

import argparse

import demos
import schedule
import stats
from demos import LOG_FIELDS
from schedule import KNOWN_MODES, OUTCOMES, TRIAL_FIELDS
from stats import fisher_exact, wilson

__all__ = ["KNOWN_MODES", "LOG_FIELDS", "OUTCOMES", "TRIAL_FIELDS", "fisher_exact", "main", "wilson"]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    schedule.add_parser(sub)
    stats.add_parser(sub)
    demos.add_parser(sub)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
