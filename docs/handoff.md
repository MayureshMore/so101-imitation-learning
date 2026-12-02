# Handoff

Updated at the end of every session. Newest session at the top.

## 2026-12-01 (night) · driver: MM · ZP's reviews of #31, #33, #34 and #36

### Done
- Restacked #31–#34 onto #30's tip `609f312`, so every branch has the UTF-8 fix. ZP's Windows test failures on #31–#34 came from the old base. No conflicts. Tips: #31 `85e969a`, #32 `3f8e9d6`, #33 `cc6f345`, #34 `a8b4346`.
- #33, `cc6f345`: the note under the agreement table says "Same failure mode" compares the mode only, so `partial (missed_grasp)` and `fail (missed_grasp)` match.
- #34, `a8b4346`:
  - The card's Use block records to `<your-org>/eval_<model>` without `no_stamp`, so a copied command can't write into our trial datasets. The template matches.
  - The curves row says "local Trackio database (D2: no Space)".
  - Tied failure modes are all listed.
- #36, `2be58f4`: the "Proposed" status line in `decisions.md` matches D12.
- 43 tests pass, also under an ISO-8859-1 locale with `-X warn_default_encoding`.

### Next
- After #28 and the plan PR merge, rebase the stack onto `main` bottom up. #31–#34 are now built on the tip of the branch below them, so cut each at the new tips above. #29 is still cut at `278c7fa`, and #36 at `a7f243c`.
- `results/train/act_pipeline_test.json` records commit `02f8fe6`. Rebasing, and later "Rebase and merge", give that commit a new SHA, so the recorded one won't be on `main`. Decide whether to keep it reachable, for example with a tag.

## 2026-12-01 (evening) · driver: MM · issues #24, #25 (tooling that needs no hardware)

### Done
- Two branches stacked on `mm/feat/colab-pipeline`. Both add tooling only; the issues stay open until the trials exist.
  - `mm/feat/scorer-agreement` (#24): `report --rescore results/rescore.csv` adds the share of trials scored the same, Cohen's kappa and a disagreement table to `RESULTS.md`. New `eval/agreement.py`, 9 tests.
  - `mm/feat/model-card` (#25): `model-card` writes a model's Hub card from its training record and config, the scored trials, the rescore and the recording log, in the layout of `docs/model_card.md`. `--draft` writes `TODO(measure)` for values not measured yet. New `eval/model_card.py`, 7 tests.
- `mm/docs/training-steps` (#18): D13 proposes 20k steps at batch size 8 for both models. `CHECK_ONLY=1 scripts/train.sh` passes with those flags.
- New code reads and writes files as UTF-8, as in #30's fix for Windows. 36 tests pass on the second branch, and pre-commit passes on every changed file.

### Next
- Rebase both with the rest of the stack as #29–#32 merge.
- Once the trials are scored: `rescore`, then `report --rescore` (#24); `model-card` for both models, then `hf upload` (#25).
- #18 (training) and #19 (QC scan) move to SP under the restructure on #1, once SP agrees.
- D13 needs the lead's yes.

### Blockers
- Both issues wait on the trials (ZP-9, ZP-10) and SP's scores (SP-6, SP-7).

## 2026-12-01 · driver: MM · issues #6, #10, #8, #12

### Done
- Followed D2 (no Trackio Space) and D4 (`MSZ-Robotics`), now that ZP accepted them on `zp/docs/plan`:
  - #8, `1115677` on `mm/fix/train-trackio`: the `train.sh` and `config.sh` comments say `TRACKIO_SPACE` stays empty, and the model card template names `MSZ-Robotics`. `CHECK_ONLY=1` passes, and the 20 tests pass.
  - #12, `6ad1ee8` on this branch: the notebook sets `HF_ORG` to `MSZ-Robotics`, leaves `TRACKIO_SPACE` empty, sends Trackio to `outputs/trackio`, and downloads that database as a second zip. Every code cell ran again locally (20 steps on `lerobot/pusht`), and the zip holds the run's 4 logged points.
- Opened the four PRs as stacked drafts, each based on the branch before it: #29 (#6, base `zp/docs/plan`), #30 (#10), #31 (#8), #32 (#12).
- ZP reviewed #29–#32 (2026-12-02 UTC). Fixes, each pushed to its own branch:
  - #30, `609f312`: every file in `eval/` is read and written as UTF-8, and stdout too when run as a script. On Windows `report --out` crashed on the `≥` in `RESULTS.md`. `train-record` refuses NaN and infinity in `--extra`, and records `config_path` relative to the repo root. 24 tests pass, also under an ISO-8859-1 locale and with `-X warn_default_encoding`.
  - #31, `bbfbfe2`: `train.sh` refuses `--seed`; the seed comes from `SEED`.
  - #32: the notebook's `RAN_BY` comment says SP runs the MM-5 trainings under the #1 restructure.
- CI: Actions had never processed an event in this repo (no `github-actions` check suite on any commit), although it was enabled. Turning Actions off and on again in the repo settings fixed it. #29's run then passed (lint and test, run 46722473839).

### Next
- After #28 and the plan PR merge: rebase #29 onto `main` with `git rebase --onto origin/main 278c7fa mm/refactor/split-evaltool`, push with `--force-with-lease`, change its base to `main` and mark it ready. CODEOWNERS then requests ZP and SP.
- After each PR merges, do the same for the next one, using the old tip of the branch before it in place of `278c7fa`. #31 and #32 are stacked on older tips of #30 and #31, so use the tips they were built on (`87f3e6e` for #31, `433377d` for #32). The rebases bring `609f312`, `1115677` and `bbfbfe2` along.
- MM-5 (#18): pick the step count, or checkpoint and resume across Colab sessions, before the clean set is up. TODO(measure): loss at the chosen step count. ZP accepted the #1 restructure, which moves MM-5 and MM-6 to SP; it takes effect once SP agrees too.
- #28 hasn't had an event since the Actions fix, so it has no CI run yet. A new push, or closing and reopening it, starts one.

### Blockers
- #28 waits on SP's review, and the plan PR waits on #28.
- MM-5 to MM-8 (#18, #19, #24, #25) wait on the recorded sets (ZP-7, ZP-8), P2's QC tool and the trials.

## 2026-11-30 (evening) · driver: MM · issue #12, Colab run

### Done
- **Hugging Face org `MSZ-Robotics`** created: free plan, type Community, owner `Mayuresh-msm16`. This is the plan's `<hf-org>`. The docs still say `<hf-org>`, and Zeel and Shradha are not members yet.
- **#12 run on Colab** (T4, Python 3.13.16, LeRobot v0.7.0, commit `02f8fe6`). The notebook ran top to bottom.
  - Model pushed to `MSZ-Robotics/act_pipeline_test`, then loaded back from the Hub with one inference step; the action has size 6, matching the dataset.
  - Measured 575.5 s per 1k steps at batch size 8, and 1% of each step waiting for data.
  - Committed `configs/act_pipeline_test.json` and `results/train/act_pipeline_test.json` (`c761701`).
- **Trackio:** creating the Space `MSZ-Robotics/so101-training` was refused with HTTP 402, because free organizations can't host Gradio Spaces (Team plan only).
  - The run `mm-act_pipeline_test-s1000` (20 points, steps 100–2000) went to Colab's local database instead. It was copied to `SO-101/trackio/colab-2026-11-30/` on Mayuresh's machine, outside git.
  - To view it: `TRACKIO_DIR=<that folder> trackio show --project so101-imitation-learning`.
- The first Colab connection failed with an SSL error to a europe-west4 runtime. A second try got a us-west4 runtime, which worked. The cause was not found; reloading and reconnecting fixed it.

### Next
- **D2 needs another look (lead):** Trackio Spaces can't live under the free org. Options:
  - a Space on one person's free account;
  - the paid Team plan;
  - local Trackio databases copied off after each run, outside git.

  Until then, the notebook's `TRACKIO_SPACE` falls back to local logging, and its training record names a Space that doesn't exist. Fix that in the notebook once D2 is settled.
- **For MM-5 (#18):** at the measured speed, 100k steps would take about 16 h on a T4, and the free Colab session here was offered about 3 h 50 min. So the step count, or checkpoint-and-resume across sessions, has to be decided before training the real models. TODO(measure): loss at the chosen step count.
- Colab now runs Python 3.13, while D1 pins 3.12. LeRobot v0.7.0 allows ≥3.12. Note it in D1, or pin the Colab runtime if that's possible.
- Replace `<hf-org>` with `MSZ-Robotics` in the docs, and invite ZP and SP to the org (needs Mayuresh's yes).
- The PR order is unchanged: #6, #10, #8, #12, after the setup and plan PRs merge.

## 2026-11-30 (later) · driver: MM · issues #8 and #12

### Done
- #8 on `mm/fix/train-trackio` (stacked on #10): `train.sh` logs to Trackio with run names `<initials>-<run>-s<seed>`, takes `RAN_BY`, `SEED`, `TRACKIO_PROJECT` and `TRACKIO_SPACE` from MM's section of `config.sh`, accepts a full dataset repo ID and an optional `DATASET_REVISION`. `CHECK_ONLY=1` validates the flags with LeRobot's own parser (`scripts/check_train_args.py`) in about 6 s, with nothing downloaded. Model card template updated for v0.7.0. D2 is still Proposed; this follows it.
- The old "stall while importing policies" did not come back: `lerobot-train --help` takes about 10 s. A parse-only check must import `lerobot.policies`, or `--policy.type` has no choices.
- #12 on `mm/feat/colab-pipeline` (stacked on #8): `notebooks/train_act_colab.ipynb`. All cells ran locally in order on a 20-step run on the cached `lerobot/pusht`, with the login, dataset pin and model source cells replaced by local stand-ins.
- PR texts for #8 and #12 are in `SO-101/pr-texts/` on Mayuresh's machine.
- MM's part of the parked v0.7.0 audit (`train.sh`, the Trackio settings, the model card) is now applied through #8. The stash still holds ZP's part (`record.sh`, `setup.md`, `README.md`) and SP's (`eval.sh`); keep it until #7 and #14 are done.

### Next
- Run the notebook on Colab once `<hf-org>` exists (set `HF_ORG`, `REPO_REF` = `mm/feat/colab-pipeline` until merged). Commit the two files it produces (`configs/act_pipeline_test.json`, `results/train/act_pipeline_test.json`) on `mm/feat/colab-pipeline`. That closes #12 and unblocks SP-4 (#14).
- After the setup and plan PRs merge, open the PRs in order: #6, #10, #8, #12, rebasing each onto `main` after the one before merges.
- Not MM's files, still mentioning W&B: `docs/setup.md` (`wandb login`, ZP-3 #7), `README.md` (training curves link, ZP-11 #27), `.env.example` (`WANDB_API_KEY`, only needed if D2 changes).

### Blockers
- #12's Colab run needs `<hf-org>` (model push and Trackio Space) and the branch on GitHub.
- MM-5 to MM-8 (#18, #19, #24, #25) wait for recorded data and trials.

## 2026-11-30 · driver: MM · issues #6 and #10

### Done
- #6 on `mm/refactor/split-evaltool` (stacked on `zp/docs/plan`): `evaltool.py` split into `schedule.py` (SP), `stats.py` (MM), `demos.py` (ZP) and `common.py`; CODEOWNERS per module. A 21-case harness shows byte-identical output before and after.
- #10 on `mm/feat/results-provenance` (stacked on #6): provenance table in `report`, `train-record` command for `results/train/<run>.json`, `rescore` command for the second scorer. 20 tests pass. `rescore.csv` gains `experiment` and `video_ref` (plan section 5.2 updated).
- PR texts for both are in `SO-101/pr-texts/` on Mayuresh's machine.

### Next
- After the setup and plan PRs merge: rebase #6 onto `main` (`git rebase --onto main zp/docs/plan mm/refactor/split-evaltool`), open its PR; then the same for #10 onto #6's merged result.
- MM-3 (#8): `train.sh` for v0.7.0 and Trackio, once ZP accepts D2 (#1).

### Blockers
- Both branches wait on #1 (Zeel opening the setup and plan PRs). Zeel's repo invitation is still pending.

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
