# Handoff

Updated at the end of every session. Newest session at the top.

## 2026-12-06 · driver: MM

### Done
- Hardware change for P1: MM ordered a Hiwonder SO-ARM101 Advanced kit (assembled, HX servos on BusLinker V3.0 boards, both cameras). It arrives on 2026-12-14, and the free return window closes on 2027-01-31. Proposed as D14 in `docs/decisions.md`.
- ZP has no P1 hardware: MM is ordering all of it, and this kit is the first order. The 30 Nov hardware note on #2 said both kits and supplies were on hand; D14 corrects that.
- Checked what LeRobot v0.7.0 (`~/lerobot`, `410c095e`) writes to the servos:
  - `lerobot-setup-motors` writes each servo's ID and baud rate to EEPROM.
  - `lerobot-calibrate` connects first, and the SO-101 `connect()` runs `configure()`: return delay, acceleration and operating mode on both arms, plus PID and the gripper's torque limits on the follower. Calibration then writes homing offsets and position limits.
  - The connect handshake only reads: it pings IDs 1–6, compares each model number with the STS3215's and reads the firmware registers.
  - `lerobot-find-cameras` captures at each camera's default mode, so it can't check 640×480 at 30 fps. `OpenCVCamera` raises an error when it can't set the size or fps, so `scripts/teleop.sh` is the real camera check.
- Drafted the compatibility test for #2, starting with a read-only probe (handshake, then raw positions, then the port closes without disabling torque). The probe imports against v0.7.0 and stops at the port error on a fake port. MM posts the comment.

### Next
- MM posted the test plan on #2. ZP accepts or changes D14.
- Before the test, ZP checks that the arm laptop really has LeRobot v0.7.0 (`410c095e`).
- When the kit arrives: ZP runs the test with the arm clear and correctly powered, and records each step's outcome in D14. All packaging stays until then.
- If it passes, ZP updates the files listed on #2. If it fails, option A, B or C in D14, decided before 2027-01-31.
- P1 stays paused until P2 and P5 ship. The compatibility test is the only P1 hardware task before 2027-01-31.

### Blockers
- No P1 hardware is on hand until the kit arrives on 2026-12-14.
- The test uses #39 (ZP-3) on the arm laptop: `CHECK_ONLY` in `scripts/record.sh` and the v0.7.0 `docs/setup.md` are there.
- This branch sits on `zp/docs/plan` (#38), and moves onto `main` once #38 merges.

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
