# Handoff

Updated at the end of every session. Newest session at the top.

## 2026-11-30 (2) · driver: SP

### Done
- Checked ZP's state: setup PR #28 is open with SP as requested reviewer; nothing is merged into `main`. Ran its CI steps locally on `8101c25`: 9 tests OK, all pre-commit hooks pass, all scripts parse.
- SP-2 (#4) on branch `sp/docs/scoring-guide`: scoring guide in `docs/failure_analysis.md` (first-unrecovered-failure rule, tie order, `hesitation` ≥ 2.0 s, `duration_s` timing, per-trial steps). Six modes kept, so no `KNOWN_MODES` change. Pilot episodes picked: 1, 4, 5, 6, 9, 15, 19, 25, 30, 46 of `lerobot/svla_so101_pickplace`.
- SP-1 (#3) is on `sp/docs/eval-protocol-v1`, pushed (previous session).

### Next
- SP: submit the review on PR #28 so ZP can merge.
- SP: score the 10 pilot episodes and fill the pilot table; send MM the episode numbers (not scores) for a blind score.
- SP-3 (#5): D11 for `lighting` and `bowl_moved`.

### Blockers
- SP-1 and SP-2 PRs wait for the setup and plan PRs (#1). Both branches add to `CONTRIBUTIONS.md` and `docs/handoff.md`, so the second to merge needs a small rebase.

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
