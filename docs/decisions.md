# Decisions

Dated entries for every design or evaluation decision. The lead (ZP) owns this file.
Changing a decision needs a new entry that says why; don't edit an old one.

Status values: **Proposed** (needs the lead's yes), **Accepted**, **Open** (options listed,
no choice yet), **Superseded by #N**.

---

## D1. Pin LeRobot v0.7.0

- **Date:** 2026-11-29 · **Proposed by:** MM · **Status:** Accepted by ZP, 2026-11-30
- **Decision:** Use LeRobot tag `v0.7.0` (commit `410c095e`) for recording, training and evaluation. Python 3.12.
- **Why:** It is the current release, and the SO-101 scripts were checked against it. Pinning one version means everyone's datasets and checkpoints load the same way.
- **Consequences:** v0.7.0 changed three things the scripts depend on: policies are evaluated with `lerobot-rollout`, not `lerobot-record` (D3); training logs to Trackio, not W&B (D2); new dataset names get a timestamp unless `--dataset.no_stamp=true` is passed (D4). The scripts on `main` predate this audit; the updates go to each owner as an issue.
- **Lead's note (2026-11-30):** Python 3.12 on our own machines. Colab now ships Python 3.13, and v0.7.0 accepts 3.12 or newer; MM's #12 test run trained and pushed a model on 3.13. So Colab's 3.13 is accepted for training, and we don't pin 3.12 there.

## D2. Experiment tracking: Trackio or W&B

- **Date:** 2026-11-29 · **Raised by:** MM · **Status:** Accepted by ZP, 2026-11-30
- **Problem:** The team rules use W&B (one project per repo, run name `<initials>-<experiment>-s<seed>`). `lerobot-train` in v0.7.0 logs to Trackio (`--trackio.enable`, `--trackio.project`, `--trackio.space_id`) and has no W&B option.
- **Options:**
  1. Trackio for P1, with the same run-name pattern. Needs a note in the team rules, because that file is shared by all four repos.
  2. Pin an older LeRobot that still has W&B. TODO(check) which version, and what else that version lacks.
  3. Keep v0.7.0 and add W&B logging ourselves. Extra code that we maintain.
- **Decision:** Option 1, Trackio. Run names follow the team pattern: `<initials>-<run>-s<seed>`. The Trackio project is named like the repo. MM raises a P1 note to the shared team rules at the weekly sync.
- **Why:** It needs no extra code and keeps the version pinned in D1. Option 2 would give up v0.7.0, and option 3 is code nobody's workstream covers.
- **Lead's note (2026-11-30), where the curves live:** no Trackio Space. Creating `MSZ-Robotics/so101-training` was refused with HTTP 402, because free Hugging Face orgs can't host Gradio Spaces. After each training run, the trainer copies Trackio's local database off Colab and keeps it outside git; curves are shared by screenshot or by sending the file. `--trackio.space_id` stays unset.
- **Why not the other two:** a Space on one person's personal account is untested and ties the curves to that account; the paid Team plan costs $20 per user per month for something a file copy does. If we need a shared live link later, a new entry can add a personal-account Space.
- **Consequence:** W&B is not used in P1, so `WANDB_API_KEY` comes out of `.env.example` (ZP-3, #7).

## D3. Evaluate policies with `lerobot-rollout`

- **Date:** 2026-11-29 · **Proposed by:** MM · **Status:** Accepted by ZP, 2026-11-30
- **Decision:** Run evaluation trials with `lerobot-rollout --strategy.type=episodic`, recording every trial to an eval dataset on the Hub, so each trial has a saved video to score from.
- **Why:** In v0.7.0, `lerobot-record` no longer runs a policy, and it refuses dataset names that start with `eval_`.

## D4. Dataset and model names

- **Date:** 2026-11-29 · **Proposed by:** MM · **Status:** Accepted by ZP, 2026-11-30
- **Decision:** Datasets are `<hf-org>/so101_cube_to_bowl_<variant>` (`_clean`, `_sloppy`), as the team rules require. Models are `<hf-org>/act_<variant>` (for example `act_clean50`). Eval datasets are `<hf-org>/eval_<experiment>_<condition>` (for example `eval_quality_clean50`), so the same model tested under different conditions gets a separate dataset for each. Every record and rollout passes `--dataset.no_stamp=true`, so the name on the Hub is exactly the name above.
- **Change from the scaffold:** the scaffold's README calls the clean dataset `so101_cube_to_bowl` with no suffix. It becomes `so101_cube_to_bowl_clean`.
- **Lead's note (2026-11-30):** `<hf-org>` is `MSZ-Robotics` (created by MM on 2026-11-30, free plan). Datasets are `MSZ-Robotics/so101_cube_to_bowl_clean`, `_sloppy` and `_practice`. `<github-org>` stays a placeholder until the team org exists.

## D5. Evaluation protocol

- **Date:** 2026-11-29 · **Drafted by:** MM · **Owner:** SP · **Status:** Proposed (in the plan, v2; SP accepts it in SP-1)
- **Draft:** `docs/eval_protocol.md`. 20 trials per condition, 4 at each spot S1–S5, in randomised order. Conditions that are compared run in interleaved blocks in the same session. Each trial is scored from its video as `success`, `partial` or `fail`, and every `partial` or `fail` gets one failure mode.
- **Proposed answer to the open question:** "cube in the bowl, arm never returns home" is `partial`, with failure mode `no_return_home`. It keeps the success test strict (cube in bowl **and** arm home) without hiding that the main goal was reached.
- **Rule:** once SP accepts this entry, it does not change during an experiment. Any later change needs a new entry.

## D6. Statistics for trial results

- **Date:** 2026-11-29 · **Proposed by:** MM · **Status:** Accepted by ZP, 2026-11-30
- **Decision:** Report every success rate as successes/trials with a Wilson 95% interval. Compare two conditions with a two-sided Fisher exact test on success vs. not-success. `eval/evaltool.py report` computes both.
- **Why:** The team rules require the number of trials and a confidence interval for robot trials. With 20 trials per condition, the Wilson interval behaves better than the normal approximation near 0% and 100%, and Fisher's test is exact for small counts.
- **Consequence:** only large differences reach p < 0.05 with 20 trials per condition. `docs/eval_protocol.md` has the table. Smaller gaps are reported as trends.

## D7. One training seed per model

- **Date:** 2026-11-29 · **Proposed by:** MM · **Status:** Accepted by ZP, 2026-11-30
- **Decision:** Train `act_clean50` and `act_sloppy50` once each, with seed 1000 and the same config.
- **Why:** The team rules ask for at least 3 seeds for learning results, but trials at the arm are the bottleneck and only ZP can run them. Three seeds per model would turn 40 `quality` trials into 120.
- **Consequence:** the README and model cards say the result comes from one seed per model, so a gap between the conditions could partly be seed variation.

## D8. Who runs, scores and checks trials

- **Date:** 2026-11-29 · **Proposed by:** MM · **Status:** Accepted by ZP, 2026-11-30
- **Decision:** ZP operates the arm in every trial and fills `video_ref` and safety notes. SP scores every trial from its video afterwards. MM rescores 10 trials per experiment, picked by `evaltool` with a fixed seed, without seeing SP's scores. MM reports the agreement with SP's scores in `RESULTS.md`. The reported results use SP's scores.
- **Why:** ZP has to be at the arm for every motor command anyway. Scoring from video, by someone who didn't run the trial, keeps the scoring step separate. The rescore shows whether the rubric gives the same answer for a second person.

## D9. Experiments

- **Date:** 2026-11-29 · **Proposed by:** MM · **Status:** Accepted by ZP, 2026-11-30
- **Decision:** Two experiments, each with its conditions interleaved:
  - `quality`: `act_clean50` vs `act_sloppy50`, 20 trials each (the headline).
  - `generalization`: `act_clean50` under `normal`, `lighting` and `bowl_moved`, 20 trials each. SP defines the exact changes (SP-3).
- **Dropped:** `data_scale`, `policy`, and the optional re-record loop. If the clean set is late, `generalization` drops to `normal` plus one change.

## D10. Trial time limit

- **Date:** 2026-11-29 · **Proposed by:** MM · **Status:** Accepted by ZP, 2026-11-30
- **Decision:** `EVAL_EPISODE_TIME_S` = 1.5 × the longest kept episode in the clean set, rounded up to the next 5 s. SP sets it once the clean set is recorded, and it doesn't change for the rest of the project.
- **Why:** The limit should come from how long the task actually takes, not from a guess. The scaffold's 30 s is a placeholder until then.

## D11. Generalization changes: `lighting` and `bowl_moved`

- **Date:** 2026-11-30 · **Proposed by:** SP · **Owner:** SP · **Status:** Proposed (needs ZP to confirm both can be set up at the arm; SP-3, #5)
- **Context:** D9 tests `act_clean50` under `normal`, `lighting` and `bowl_moved`. Each change must be something the clean demos never saw, must change **one** thing only, and must be repeatable exactly, because the three conditions are interleaved block by block in the same session.
- **`normal`:** the recording scene from `docs/SOP.md` §2, unchanged, with the lamp below switched off.

### `bowl_moved`

- **What changes:** the bowl's position only. Same bowl, same orientation, same cube spots S1–S5, same lighting.
- **Where:** the bowl is shifted sideways, as seen from the front camera, until its new outline no longer overlaps the recorded outline. Shift = the bowl's outer diameter + 20 mm, measured from the recorded outline's edge to the new outline's edge in the same direction. Shift: TODO(measure) mm, direction: TODO(measure) (left or right).
- **Choosing the direction (ZP, at ZP-5):** take the side that:
  1. keeps the whole bowl in the front camera's view;
  2. is in the wrist camera's view when the arm is above the bowl;
  3. is within the arm's reach, checked by ZP with teleop only, no policy running;
  4. covers no cube spot and doesn't block the path from any spot to the bowl.
  If both sides pass, take the one farther from the spots. If neither passes, reduce the shift in steps of 10 mm until one does, but never so far that the new outline overlaps the old one. If that happens, tell SP before any trial runs: a partial overlap is a different experiment.
- **Why no overlap:** with an overlapping bowl, a policy that ignores the camera and drops the cube at the memorised place could still succeed. With no overlap, success means the policy found the bowl.
- **Repeating it each block:** mark the new position with two small corner ticks on the far side of the bowl, outside both camera views where possible. Lay them at ZP-5 (#11), before the clean and sloppy sets are recorded, and leave them for the rest of P1, so the demos and all three conditions see the same marks. Photo: `media/scene_bowl_moved.jpg` (top-down, bowl in the new position, ruler in frame).

### `lighting`

- **What changes:** one extra light. The room lighting stays as in SOP §2, and nothing else moves.
- **Where:** a desk lamp on one side of the table, pointed at the centre of the cube spots, so the cube and bowl cast clearly different shadows from the recording scene. Lamp: TODO(measure) (model and bulb), side: left, as seen from the front camera (ZP, #5), distance from the arm base: TODO(measure) mm, bulb height above the table: TODO(measure) mm.
- **Constraints:**
  - The lamp itself is never visible in either camera, including the wrist camera while ZP teleoperates over all five spots and the bowl.
  - It stays in place, switched off, from ZP-5 on: while the demos are recorded and during `normal` and `bowl_moved` trials, so moving it doesn't take time and can't shift it between blocks.
  - No direct sun, as in the SOP. Camera settings are the same as when the clean set was recorded; don't adjust them for this condition.
- **Repeating it each session:**
  - Tape the lamp's base and mark the head's angle.
  - At the first `lighting` session, save one front-camera frame with the lamp on and the cube on S3 as `media/lighting_ref_front.jpg`.
  - At the start of every later session, switch the lamp on, put the cube on S3 and compare the live front view with that frame: the cube's shadow should fall in the same direction and have the same length. If it doesn't, fix the lamp before any trial runs.

### Fallback and consequences

- **If the clean set is late** (D9: `normal` plus one change): keep `bowl_moved`. Its setup is a measured distance, so it's the more exactly repeatable of the two, and it tests whether the policy looks at the bowl at all.
- **Scene marks are in the demos too:** the `bowl_moved` corner ticks and the lamp (switched off) go in at ZP-5, before any demo is recorded. So the only things that differ from the demos are the bowl's position in `bowl_moved` and the lamp being on in `lighting` (ZP's suggestion on #5).
- **Once ZP confirms:** ZP fills the `TODO(measure)` values at ZP-5 (#11), with the photos, and accepts this entry as lead. It doesn't change during the experiment.
