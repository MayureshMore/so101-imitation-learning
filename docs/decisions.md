# Decisions

Dated entries for every design or evaluation decision. The lead (ZP) owns this file.
Changing a decision needs a new entry that says why; don't edit an old one.

Status values: **Proposed** (needs the lead's yes), **Accepted**, **Open** (options listed,
no choice yet), **Superseded by #N**.

---

## D1. Pin LeRobot v0.7.0

- **Date:** 2026-11-29 · **Proposed by:** MM · **Status:** Proposed
- **Decision:** Use LeRobot tag `v0.7.0` (commit `410c095e`) for recording, training and evaluation. Python 3.12.
- **Why:** It is the current release, and the SO-101 scripts were checked against it. Pinning one version means everyone's datasets and checkpoints load the same way.
- **Consequences:** v0.7.0 changed three things the scripts depend on: policies are evaluated with `lerobot-rollout`, not `lerobot-record` (D3); training logs to Trackio, not W&B (D2); new dataset names get a timestamp unless `--dataset.no_stamp=true` is passed (D4). The scripts on `main` predate this audit; the updates go to each owner as an issue.

## D2. Experiment tracking: Trackio or W&B

- **Date:** 2026-11-29 · **Raised by:** MM · **Status:** Open (needs ZP and MM)
- **Problem:** The team rules use W&B (one project per repo, run name `<initials>-<experiment>-s<seed>`). `lerobot-train` in v0.7.0 logs to Trackio (`--trackio.enable`, `--trackio.project`, `--trackio.space_id`) and has no W&B option.
- **Options:**
  1. Trackio for P1, with the same run-name pattern. Needs a note in the team rules, because that file is shared by all four repos.
  2. Pin an older LeRobot that still has W&B. TODO(check) which version, and what else that version lacks.
  3. Keep v0.7.0 and add W&B logging ourselves. Extra code that we maintain.
- **Decision:** TODO

## D3. Evaluate policies with `lerobot-rollout`

- **Date:** 2026-11-29 · **Proposed by:** MM · **Status:** Proposed
- **Decision:** Run evaluation trials with `lerobot-rollout --strategy.type=episodic`, recording every trial to an eval dataset on the Hub, so each trial has a saved video to score from.
- **Why:** In v0.7.0, `lerobot-record` no longer runs a policy, and it refuses dataset names that start with `eval_`.

## D4. Dataset and model names

- **Date:** 2026-11-29 · **Proposed by:** MM · **Status:** Proposed
- **Decision:** Datasets are `<hf-org>/so101_cube_to_bowl_<variant>` (`_clean`, `_sloppy`), as the team rules require. Models are `<hf-org>/act_<variant>` (for example `act_clean50`). Eval datasets are `<hf-org>/eval_<model>`. Every record and rollout passes `--dataset.no_stamp=true`, so the name on the Hub is exactly the name above.
- **Change from the scaffold:** the scaffold's README calls the clean dataset `so101_cube_to_bowl` with no suffix. It becomes `so101_cube_to_bowl_clean`.

## D5. Evaluation protocol

- **Date:** 2026-11-29 · **Drafted by:** MM · **Owner:** SP · **Status:** Open (SP decides before the first trial)
- **Draft:** `docs/eval_protocol.md`. 20 trials per condition, 4 at each spot S1–S5, in randomised order. Conditions that are compared run in interleaved blocks in the same session. Each trial is scored from its video as `success`, `partial` or `fail`, and every `partial` or `fail` gets one failure mode.
- **Open question:** is "cube in the bowl, arm never returns home" a `partial` or a `fail`? The scaffold says `partial`.
- **Rule:** once SP accepts this entry, it does not change during an experiment. Any later change needs a new entry.

## D6. Statistics for trial results

- **Date:** 2026-11-29 · **Proposed by:** MM · **Status:** Proposed
- **Decision:** Report every success rate as successes/trials with a Wilson 95% interval. Compare two conditions with a two-sided Fisher exact test on success vs. not-success. `eval/evaltool.py report` computes both.
- **Why:** The team rules require the number of trials and a confidence interval for robot trials. With 20 trials per condition, the Wilson interval behaves better than the normal approximation near 0% and 100%, and Fisher's test is exact for small counts.
- **Consequence:** only large differences reach p < 0.05 with 20 trials per condition. `docs/eval_protocol.md` has the table. Smaller gaps are reported as trends.

## D15. Restructure: SP leads P1 and owns the physical work

- **Date:** 2026-12-07 · **Proposed by:** MM · **Status:** Proposed (SP accepts by approving this PR)
- **Decision:** SP becomes the P1 lead, with MM as backup. SP owns the arm build, LeRobot setup and calibration, the recording SOP, recording demos, running trials, failure analysis and the generalization experiment. MM owns ACT training on Colab, statistical evaluation and running P2's QC scan on P1 data. ZP only scores trials from saved videos, which is off the critical path.
- **Why:** tasks assigned to ZP were stalling for days and blocking training, which waits on recorded demos. Putting every physical task with the person who has the hardware removes the hand-off.
- **Consequence:** supersedes D12's exception that left recording with ZP (D12 is on an unmerged branch; this entry wins when both land). `CLAUDE.md` and `.github/CODEOWNERS` change in the same PR. The backup merges and updates `docs/STATUS.md` after 48 hours without the lead; the 3-day rule and a WIP cap of 2 tasks per person apply (team `CLAUDE.md` section 11).
