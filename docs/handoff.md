# Handoff

Updated at the end of every session. Newest session at the top.

## 2026-12-07 · driver: MM (restructure, PR #41)

### Done
- Team restructure: SP is P1 lead, MM backup. `CLAUDE.md` (new shared rules), `.github/CODEOWNERS`
  and D15 in `docs/decisions.md` on `mm/docs/restructure-2026-12-07`.

### Next
- SP: review and approve #41 (accepts D15). Then reassign the open P1 issues: every physical task
  (build, calibration, SOP, recording, trials, failure analysis, generalization) to SP; ZP keeps
  only scoring trials from videos.
- MM: ACT training once demos are recorded; statistics; P2 QC scan on P1 data.
- **Picking up the new rules:** they take effect in a Claude Code session once this PR is merged
  and you `git switch main && git pull`. Claude Code reads `CLAUDE.md` at the start of every
  session, so nothing else needs installing. A branch made before the merge still has the old
  `CLAUDE.md`: rebase it onto `main` (or merge `main` into it) before the next session on it.

### Blockers
- CI did not start on 2026-12-07 (GitHub Actions incident from 19:29 UTC); re-run once it clears.
- D12 is on an unmerged branch; D15 supersedes its recording exception.

## 2026-11-29 · driver: MM

### Done
- Team setup on branch `zp/chore/team-setup`, done for the lead (ZP): team `CLAUDE.md`, `.github/CODEOWNERS`, PR template, `CONTRIBUTIONS.md`, `docs/STATUS.md`, `docs/decisions.md`, this file, `.gitignore` and `.env.example`, pre-commit hooks (gitleaks, ruff lint and format, file checks) and a CI workflow.
- Started `docs/plan.md` (milestones, interfaces, issue list), for the team to approve.

### Next
- ZP opens the setup PR from their own account; a reviewer who is not ZP approves; ZP merges with "Rebase and merge".
- Team approves `docs/plan.md`; then the issues are created and assigned.

### Blockers
- `<github-org>`, `<hf-org>` and `<wandb-team>` are still placeholders.
- Decision D2 (Trackio or W&B) is open.
- Repo settings (collaborators, labels, milestones, branch protection) wait for MM's yes.

### Parked work (MM, not committed)
- **LeRobot v0.7.0 audit**, in `git stash` as "MM 2026-11-29: LeRobot v0.7.0 audit…". Run `git stash show -p` to see it. It touches:
  - ZP's files: `scripts/record.sh` (add `--dataset.no_stamp=true`), `docs/setup.md` (Python 3.12, `git checkout v0.7.0`, install extras).
  - SP's file: `scripts/eval.sh` (switch to `lerobot-rollout --strategy.type=episodic`).
  - MM's files: `scripts/train.sh` (Trackio flags, optional policy argument), `docs/model_card.md`.
  - Shared: `scripts/config.sh` (Trackio variables), `README.md`, `PLAN.md`.
  Each owner gets an issue with their part. Don't apply the stash to a branch as a whole.
- **Demo-quality prototype**, untracked in `analysis/`. It overlaps P2's rule-based checks (ZP's P2 workstream), so it stays out of this repo. Its findings go to P2 as an issue (MM to file it, after asking).
- Outside the repo: LeRobot v0.7.0 checkout in `~/lerobot`, conda env `lerobot` (pre-commit is installed in it).
