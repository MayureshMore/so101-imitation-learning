# Handoff

Updated at the end of every session. Newest session at the top.

## 2026-12-01 · driver: SP

### Done
- SP-4 (#14), from ZP's review: the `scripts/eval.sh` header now says the arm *moves* back to its start pose (1 s at each reset and after ←, 3 s when Esc stops the run), hands clear until it stops, and cut power for a collision. The ← line points to the redo rule in `docs/eval_protocol.md`. Timings checked in LeRobot v0.7.0 `rollout/strategies/episodic.py` and `core.py`.

### Next
- SP: approve setup PR #28; then open the SP-1 to SP-4 PRs once the plan PR merges.

### Blockers
- Setup PR #28 still has no approval; MM's PRs #29 to #37 and all SP PRs wait on it.

## 2026-11-30 (4) · driver: SP

### Done
- SP-4 (#14) on branch `sp/fix/eval-rollout`: `scripts/eval.sh` runs `lerobot-rollout --strategy.type=episodic` with `--dataset.no_stamp=true` and D4 names; `CHECK_ONLY=1` runs `scripts/check_rollout_args.py`.
- Installed LeRobot v0.7.0 (`410c095e`) in `~/lerobot` with a uv venv on Python 3.12.14 (macOS), extras `feetech,core_scripts`. The clone skips git-lfs files (git-lfs isn't installed); they're only test assets.
- Argument check, no arm, fake port, `HF_USER=MSZ-Robotics`:
  - `MSZ-Robotics/act_pipeline_test` with no `--rename_map`: fails with a camera mismatch, as `lerobot-rollout` would at the arm. The test model was trained on `lerobot/svla_so101_pickplace` (cameras `up`, `side`); our `config.sh` cameras are `wrist`, `front`.
  - Same model with `--rename_map` mapping `front`→`up`, `wrist`→`side`: passes.
  - `act_clean50` as the eval name: refused (not D4). `--strategy.type=base`: refused.
  - No dataset folder created in `~/.cache/huggingface/lerobot`.

### Next
- MM: train `act_clean50` and `act_sloppy50` on our datasets, so their camera names are `wrist` and `front` and no rename map is needed. Run `CHECK_ONLY=1 scripts/eval.sh` against each model before ZP's first trial.
- `docs/model_card.md` (MM) still shows the old `lerobot-record --policy.path` eval command and `eval_act_clean50`.

### Blockers
- PR waits for the setup and plan PRs (#1).

## 2026-11-29 · driver: MM

### Done
- Team setup on branch `zp/chore/team-setup`, done for the lead (ZP): team `CLAUDE.md`, `.github/CODEOWNERS`, PR template, `CONTRIBUTIONS.md`, `docs/STATUS.md`, `docs/decisions.md`, this file, `.gitignore` and `.env.example`, pre-commit hooks (gitleaks, ruff lint and format, file checks) and a CI workflow.
- Plan v2 on branch `zp/docs/plan`: `docs/plan.md` rewritten with scope, decisions, a week-by-week task table for ZP, MM and SP, milestones, interfaces and 27 issues. Proposed decisions D2, D5 and D7–D10 added to `docs/decisions.md`. `PLAN.md` now points to `docs/plan.md`.
- ZP (`zeelpatel2`) and SP (`Shradhapujari`) invited to the GitHub repo with write access.
- 2026-11-30: the repo moved to `Robotics Projects/SO-101/so101-imitation-learning` on Mayuresh's machine. Files that aren't in git (PR texts, the team kickoff, notes, the prototype) sit beside it in `SO-101/`; see `SO-101/README.md`.
- Both branches pushed. Issues #1–#27 created from plan section 6, with "Blocked by" links. MM's 8 issues are assigned to MM; ZP's and SP's can't be assigned until they accept the repo invitations. PR texts are in `/tmp/pr-zp-chore-team-setup.md` and `/tmp/pr-zp-docs-plan.md`.

### Next
- ZP and SP accept the repo invitations; then assign their issues:
  `gh issue edit 1 2 7 9 11 13 15 16 20 21 27 --add-assignee zeelpatel2` and
  `gh issue edit 3 4 5 14 17 22 23 26 --add-assignee Shradhapujari`.
- ZP opens the setup PR from their own account; a reviewer who is not ZP approves; ZP merges with "Rebase and merge".
- ZP opens the plan PR after the setup PR merges, then marks D1–D10 Accepted (#1).

### Blockers
- `<github-org>`, `<hf-org>` and `<wandb-team>` are still placeholders.
- Labels, milestones and branch protection wait for MM's yes.

### Parked work (MM, not committed)
- **LeRobot v0.7.0 audit**, in `git stash` as "MM 2026-11-29: LeRobot v0.7.0 audit…". Run `git stash show -p` to see it. It touches:
  - ZP's files: `scripts/record.sh` (add `--dataset.no_stamp=true`), `docs/setup.md` (Python 3.12, `git checkout v0.7.0`, install extras).
  - SP's file: `scripts/eval.sh` (switch to `lerobot-rollout --strategy.type=episodic`).
  - MM's files: `scripts/train.sh` (Trackio flags, optional policy argument), `docs/model_card.md`.
  - Shared: `scripts/config.sh` (Trackio variables), `README.md`. Its `PLAN.md` change is obsolete now that `PLAN.md` points to `docs/plan.md`.
  These are issues ZP-3 (ZP), SP-4 (SP) and MM-3 (MM) in `docs/plan.md`. Don't apply the stash to a branch as a whole.
- **Demo-quality prototype**, outside the repo in `../prototypes/demo_quality/` (with its results on `lerobot/svla_so101_pickplace`). It overlaps P2's rule-based checks (ZP's P2 workstream), so it stays out of this repo. Its findings go to P2 as an issue (MM to file it, after asking).
- Outside the repo: LeRobot v0.7.0 checkout in `~/lerobot`, conda env `lerobot` (pre-commit is installed in it).
