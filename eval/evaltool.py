#!/usr/bin/env python3
"""Schedule, score and summarise SO-101 evaluation trials. Uses only the standard library.

  schedule  append a balanced, randomised trial order to results/trials.csv
  report    summary, success by spot, failure modes and pairwise comparisons (Markdown);
            with --rescore, also how well the blind second scorer agreed (Cohen's kappa)
  demos     summarise results/recording_log.csv: episodes per spot, re-records, flaw tags
  rescore   pick trials for a second, blind scorer and append them to results/rescore.csv
  train-record  write results/train/<run>.json for one training run
  model-card    write a model's Hugging Face card from results/
  qc-compare    compare P2's QC scan flags with the flaws tagged in results/recording_log.csv

Examples:
  python eval/evaltool.py schedule --experiment quality --conditions clean50 sloppy50 \\
      --trials 20 --spots 5 --seed 1 --append results/trials.csv
  python eval/evaltool.py report results/trials.csv --rescore results/rescore.csv --out results/RESULTS.md
  python eval/evaltool.py demos results/recording_log.csv
  python eval/evaltool.py rescore results/trials.csv --experiment quality --seed 1 \\
      --append results/rescore.csv
  python eval/evaltool.py model-card results/train/act_clean50.json --experiment quality \\
      --condition clean50 --generalization generalization --out results/model_cards/act_clean50.md
  python eval/evaltool.py qc-compare results/recording_log.csv results/qc/so101_cube_to_bowl_clean.csv \\
      results/qc/so101_cube_to_bowl_sloppy.csv --out results/qc/compare.md
"""

# Command-line entry point only. Each subcommand lives in its owner's module:
#   schedule.py      SP (trial protocol, trials.csv schema)
#   stats.py         MM (report, Wilson interval, Fisher exact test)
#   agreement.py     MM (scorer agreement for report --rescore, Cohen's kappa)
#   demos.py         ZP (recording log summary)
#   rescore.py       MM (second-scorer pick)
#   train_record.py  MM (training-run provenance)
#   model_card.py    MM (model cards from results/)
#   qc_compare.py    MM (P2's QC scan vs. recorded flaws)
#   common.py        shared helpers, including provenance
from __future__ import annotations

import argparse
import sys

import demos
import model_card
import qc_compare
import rescore
import schedule
import stats
import train_record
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
    rescore.add_parser(sub)
    train_record.add_parser(sub)
    model_card.add_parser(sub)
    qc_compare.add_parser(sub)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    # A Windows pipe (Git Bash, `> file`) defaults to cp1252, which can't print the report's ≥ or –.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    main()
