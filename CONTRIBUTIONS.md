# Contributions

Who did what in P1. Update this file in every PR. Resume bullets and any paper credit come
from this file only, so list only work you did yourself.

Workstreams (from the team rules):

| Person | Workstream in P1 |
|---|---|
| Zeel Patel (ZP), lead | Arm build, calibration, recording SOP, recording demos |
| Mayuresh More (MM) | Training pipeline (ACT on Colab), statistical evaluation, running P2's QC tool on P1 data |
| Shradha Pujari (SP) | Trial protocol and scoring rubric, scoring trials from saved videos, failure analysis, generalization experiment |

Entries say when someone worked inside another person's workstream.

## Zeel Patel (ZP)

- Lead: owns scope, `docs/decisions.md` and merges.
- **2026-11-30, decisions (#1).** Accepted D1–D4 and D6–D10 as lead. Chose no Trackio Space for D2 (local database copied off Colab), accepted Colab's Python 3.13 in D1, and set `<hf-org>` to `MSZ-Robotics` in D4.

## Mayuresh More (MM)

- **2026-11-29, initial scaffold (`eb43a7e`, on `main`).** Done before the team split, so it
  covers every workstream: README, plan, setup notes, recording SOP, evaluation protocol,
  failure-analysis template, model card template, the `scripts/` wrappers, and
  `eval/evaltool.py` with its tests. These are drafts. Each owner reviews and takes over
  the files in their workstream (see `.github/CODEOWNERS`).
  - In ZP's workstream: `docs/setup.md`, `docs/SOP.md`, `scripts/teleop.sh`, `scripts/record.sh`, `results/recording_log.csv`.
  - In SP's workstream: `docs/eval_protocol.md`, `docs/failure_analysis.md`, `scripts/eval.sh`, `results/trials.csv`, and the `schedule` command in `evaltool.py`.
  - In MM's workstream: `scripts/train.sh`, `docs/model_card.md`, and the statistics in `evaltool.py` (`report`, Wilson interval, Fisher exact test).
- **2026-11-29, team setup (branch `zp/chore/team-setup`).** Done for the lead (ZP):
  `CLAUDE.md`, `CODEOWNERS`, PR template, this file, `docs/STATUS.md`, `docs/handoff.md`,
  `docs/decisions.md`, pre-commit hooks, ruff config and CI.
- **2026-11-29, project plan (branch `zp/docs/plan`).** Done for the lead (ZP): `docs/plan.md`
  v2 (scope, week-by-week tasks for all three, milestones, interfaces, issue list) and the
  proposed decisions D2, D5 and D7–D10 in `docs/decisions.md`. The lead approves or changes them.
- **2026-11-29, not yet committed:** an audit of the scripts against LeRobot v0.7.0, and a
  prototype demo-quality checker that belongs to P2. Both are described in `docs/handoff.md`
  and go to their owners through issues.

## Shradha Pujari (SP)

- **2026-11-30, trial protocol v1 (#3, SP-1).** Froze `docs/eval_protocol.md` against plan v2: cut the experiments to `quality` and `generalization` (D9), accepted D5, defined safety stops and how they are scored, the redo rule, the reset procedure for `lerobot-rollout`, the three-pass fill of `results/trials.csv` (D8), the `video_ref` format (D4), the time-limit rule (D10) and how `evaltool schedule` interleaves conditions. Rewrote MM's scaffold draft; the significance table is MM's, unchanged.
