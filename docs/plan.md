# P1 plan: milestones, interfaces and issues

**Status:** draft for team approval · drafted by MM on 2026-11-29 · lead: ZP

No GitHub issues exist until the team approves this plan. Issue IDs below (`P1-01`…) get
replaced by real issue numbers when the issues are created.

| Person | Workstream label | Owns |
|---|---|---|
| ZP (lead) | `ws:arm-data` | Arm build, calibration, recording SOP, recording demos |
| MM | `ws:training-stats` | Training pipeline (ACT on Colab), statistics, running P2's QC tool on P1 data |
| SP | `ws:protocol-analysis` | Trial protocol and rubric, scoring from video, failure analysis, generalization experiment |

Lead-only work (scope, decisions, write-up) gets `ws:lead`.

## 1. Milestones

Weeks follow the original plan (weeks 3–6). This assumes week 3 starts on Monday 30 November
2026; the lead should correct this if it's wrong.

| # | Milestone | Week | Owners | Needs |
|---|---|---|---|---|
| M0 | Setup and interfaces merged, decisions D1–D6 settled | 3 | ZP | — |
| M1 | Arm ready: built, supplies labelled, calibrated, teleop works | 3 | ZP | parts on hand |
| M2 | Protocol frozen: rubric, failure modes, generalization design | 3–4 | SP | M0 |
| M3 | Pipeline proven: Colab training on a public SO-101 dataset, provenance in `results/`, eval script checked | 3–4 | MM, SP | M0 (D2) |
| M4 | Data recorded and checked: clean and sloppy sets on the Hub, P2 QC run | 4 | ZP, MM | M1, `<hf-org>`, P2's M1 for the QC part |
| M5 | `quality` experiment: train both models, run 40 trials, score, report | 5 | all | M2, M3, M4 |
| M6 | `generalization` experiment and failure analysis | 6 | SP, ZP, MM | M5 |
| M7 | Write-up: README results, "What failed", GIF, video, model card | 6 | ZP + all | M5, M6 |

**Critical path:** the hardware chain (P1-03 → 05 → 06 → 07 → 08 → 09), then training, trials
and scoring. MM and SP should have the pipeline (M3) and protocol (M2) ready before the
datasets exist, so nobody waits once the data arrives.

## 2. Interfaces

These come first, as the first PR after setup (`P1-01`), so the three workstreams can run in
parallel. Changing one afterwards needs a PR reviewed by the lead and every owner who uses it.

### 2.1 Names (decision D4)

| Thing | Name | Written by | Read by |
|---|---|---|---|
| Clean dataset | `<hf-org>/so101_cube_to_bowl_clean` | ZP | MM, SP |
| Sloppy dataset | `<hf-org>/so101_cube_to_bowl_sloppy` | ZP | MM |
| Practice dataset (SOP dry run) | `<hf-org>/so101_cube_to_bowl_practice` | ZP | — |
| Trained model | `<hf-org>/act_<condition>`, e.g. `act_clean50`, `act_sloppy50` | MM | ZP, SP |
| Eval dataset (trial videos) | `<hf-org>/eval_<experiment>_<condition>`, e.g. `eval_quality_clean50` | trial runner | SP |
| Tracking run | `<initials>-<experiment>-s<seed>`, e.g. `mm-act_clean50-s1000` | MM | all |

All record and rollout commands pass `--dataset.no_stamp=true`, so these names appear on the
Hub exactly as written. `scripts/eval.sh` adds the `eval_` prefix itself.

### 2.2 Files in `results/`

**`results/recording_log.csv`**: ZP writes it, MM and SP read it. One row per recording attempt.

| Column | Meaning |
|---|---|
| `dataset` | Dataset name without the org, e.g. `so101_cube_to_bowl_clean` |
| `episode` | LeRobot episode index (from 0) for kept episodes; blank for a re-recorded attempt |
| `spot` | Cube spot 1–5 (`S3` is also accepted) |
| `kept` | `yes` or `redo` |
| `flaws` | Sloppy set only: `;`-separated tags from SOP §7 (`hesitation`, `regrasp`, `uneven_speed`, `approach_angle`, `path_detour`) |
| `duration_s` | Episode length in seconds |
| `notes` | Free text; the reason for every `redo` |

**`results/trials.csv`**: one row per trial. Three people fill it, at different times, in separate PRs.

| Column | Filled by | When |
|---|---|---|
| `order`, `experiment`, `condition`, `trial`, `spot` | SP, with `evaltool schedule` | before the experiment |
| `video_ref` (`eval_<experiment>_<condition>#<episode_index>`), `notes` for safety stops | trial runner | during the session |
| `outcome` (`success` / `partial` / `fail`), `failure_mode`, `duration_s` | SP, from the video | after the session |

`failure_mode` must be one of the modes defined in `docs/failure_analysis.md`, and
`KNOWN_MODES` in the eval code must match that list. SP owns both.

**`results/RESULTS.md`**: written only by `evaltool report` (MM). Nobody edits it by hand.

**`results/train/<run_name>.json`** (new; MM): one file per training run, with `commit`,
`config_path`, `seed`, `dataset_repo_id`, `dataset_revision`, `policy_repo_id`,
`tracking_run_id`, `steps`, `date`, `ran_by`.

**`results/qc/<dataset>.csv`** (new; MM): the output of P2's `demo-qc scan <repo_id>`,
unchanged. Its columns are fixed by `robot-demo-qc/README.md`. P1 only reads it and never
adds columns.

Every file in `results/` records the commit SHA, config, seeds, dataset repo ID and
revision, run ID and date, as the team rules require (`P1-12`).

### 2.3 Shared code

- `eval/evaltool.py` currently holds all three workstreams. `P1-11` splits it into `eval/schedule.py` (SP), `eval/stats.py` (MM) and `eval/demos.py` (ZP), with `evaltool.py` kept as the command-line entry point, so each owner edits only their own file.
- `scripts/config.sh` gets one labelled section per owner: hardware and recording (ZP), training and tracking (MM), evaluation timing (SP).

### 2.4 Physical interfaces

- Spots S1–S5: ZP marks and measures them, documents them in the SOP with `media/scene_top.jpg`. SP's schedules refer to them as 1–5.
- Generalization conditions: SP defines each change so it can be repeated (for example, "bowl moved __ mm left"). ZP sets them up at the arm.
- Motor commands run only with ZP present and the arm confirmed clear and correctly powered.

## 3. Issues

`Blocked by` lists issues in this table. "Setup PR" is `zp/chore/team-setup`.

### Lead (ZP, `ws:lead`)

| ID | Task | Blocked by | Acceptance criteria |
|---|---|---|---|
| P1-01 | Interfaces PR: section 2 as `docs/interfaces.md`, owner sections in `config.sh`, rename the clean dataset to `_clean` in README and SOP | setup PR | Merged; reviewed by MM and SP |
| P1-02 | Settle decisions D1–D6 and the open questions in section 5 (D2 with MM, D5 with SP) | — | Each entry in `docs/decisions.md` is Accepted or rewritten |
| P1-26 | README: results table, "What failed and how I fixed it", demo GIF, 60–90 s video | P1-17, P1-24, P1-25 | Every number links to a `results/` file |

### ZP (`ws:arm-data`)

| ID | Task | Blocked by | Acceptance criteria |
|---|---|---|---|
| P1-03 | Label both power supplies, build both arms, set motor IDs (physical) | parts on hand | Measured voltage on each supply and arm jack; NOTES.md setup record filled; a photo per stage in `media/build/` |
| P1-04 | Update `docs/setup.md` and `scripts/record.sh` for LeRobot v0.7.0 (MM's parked patch) | P1-02 | Python 3.12 and v0.7.0 in setup.md; `record.sh` passes `--dataset.no_stamp=true`; argument check passes with no arm connected |
| P1-05 | Calibrate both arms, check teleop (physical) | P1-03 | Calibration files copied to `calibration/`; ports in `config.sh`; 10 clean picks in a row logged in NOTES.md |
| P1-06 | Fix the scene: tape base, cameras, bowl; mark and measure S1–S5; camera indices (physical) | P1-05 | `media/scene_top.jpg`; every `__` in SOP §2–3 filled; indices in `config.sh` |
| P1-07 | SOP dry run: 5 practice episodes, replay them in the visualizer | P1-04, P1-06 | Practice dataset on the Hub; SOP v1 with no `__` left |
| P1-08 | Record the clean set: 50 kept episodes, 10 per spot | P1-07, `<hf-org>` | Every attempt in `recording_log.csv`; `evaltool demos` shows 10 per spot; dataset card names the recorder, date and commit |
| P1-09 | Record the sloppy set: 50 episodes, about 10 per flaw tag, mixed across spots | P1-08 | Same as P1-08, plus tag counts from `evaltool demos` |
| P1-10a | Run the `quality` trials at the arm (physical) | P1-15, P1-20, P1-21 | Every scheduled row has `video_ref`; safety stops noted; eval datasets on the Hub |
| P1-10b | Run the `generalization` trials at the arm (physical) | P1-10a, P1-21, P1-22 | Same as P1-10a |

### MM (`ws:training-stats`)

| ID | Task | Blocked by | Acceptance criteria |
|---|---|---|---|
| P1-11 | Split `evaltool.py` into one module per owner (section 2.3) | setup PR | Same commands and output; all tests pass; reviewed by SP and ZP |
| P1-12 | Provenance: `report` writes commit SHA, input-file hash and date; writer and test for `results/train/<run>.json` | P1-11 | Tests cover both |
| P1-13 | Update `scripts/train.sh` for v0.7.0 and the D2 choice; finish the argument check (the last attempt stalled while importing policies) | P1-02 | Argument check passes; `docs/model_card.md` updated |
| P1-14 | Colab notebook: short ACT run on the public `lerobot/svla_so101_pickplace` dataset | P1-12, P1-13 | Runs top to bottom on a fresh Colab; tracking run exists; checkpoint `<hf-org>/act_pipeline_test` loads in LeRobot; `results/train/` JSON written |
| P1-15 | Train `act_clean50` and `act_sloppy50` with the same config and seeds | P1-08, P1-09, P1-14 | Config in `configs/`; one `results/train/` JSON per run; models on the Hub with model card stubs |
| P1-16 | Run P2's `demo-qc scan` on the clean and sloppy sets; compare its flags with the logged flaw tags | P1-08, P1-09, P2 M1 | Both `results/qc/` CSVs; the comparison table comes from a script |
| P1-17 | Run `evaltool report` after each experiment; fill the model card from `results/` only | P1-23 | `results/RESULTS.md` committed; model card on the Hub |

### SP (`ws:protocol-analysis`)

| ID | Task | Blocked by | Acceptance criteria |
|---|---|---|---|
| P1-18 | Freeze the trial protocol (D5): the `partial` rule, safety stops, reset procedure, time limit, who runs trials | — | D5 Accepted; `eval_protocol.md` v1 with no open questions |
| P1-19 | Failure-mode scoring guide; pilot it on about 10 episodes of `lerobot/svla_so101_pickplace` | — | Final mode list in `failure_analysis.md` matching the code; rules for picking the first failure and timing `duration_s`; pilot notes (these are demos, so the pilot tests the procedure, not policy failures) |
| P1-20 | Update `scripts/eval.sh` to `lerobot-rollout` (MM's parked patch); check eval dataset names | P1-02, P1-14 | Argument check passes with P1-14's checkpoint and no arm connected |
| P1-21 | Generate the `quality` and `generalization` schedules | P1-11, P1-18, P1-22 | Rows committed to `trials.csv`; seed in the commit message |
| P1-22 | Design the `generalization` experiment: conditions, how to repeat each change, model, trial count | — | `docs/decisions.md` entry; ZP confirms it can be set up at the arm |
| P1-23 | Score the `quality` trials from the saved videos | P1-10a | Every row has `outcome`, `duration_s`, and `failure_mode` where needed; `evaltool report` runs with no errors |
| P1-24 | Failure analysis: fill `failure_analysis.md` from `RESULTS.md`; a GIF of each common mode | P1-17, P1-23 | Each mode linked to evidence in `recording_log.csv` |
| P1-25 | Score the `generalization` trials and write up its results | P1-10b | Same checks as P1-23; a results section for the experiment |

## 4. What can start now

- **Now, with no hardware and no other workstream:** P1-01 and P1-02 (ZP); P1-11 and P1-12 (MM); P1-18, P1-19 and P1-22 (SP). Also P1-03 if the arm parts are on hand.
- **Right after decisions (P1-02):** P1-04 (ZP), P1-13 → P1-14 (MM), then P1-20 (SP).
- **Wait on hardware:** P1-05 to P1-10b.
- **Wait on another workstream:** P1-15 and P1-16 (ZP's datasets, and P2's M1 for P1-16), P1-21 (protocol), P1-23 to P1-25 (trials), P1-17 (scoring).

Load: ZP has 9 workstream tasks, most of them physical and on the critical path, plus 3 lead
tasks; MM has 7; SP has 8. If ZP falls behind, MM and SP can take on reviews, scripts and
analysis templates, or P2 work, but hardware stays with ZP.

## 5. Open questions for the lead

1. **Who runs trials at the arm?** Draft: ZP, as the physical owner. SP can run them with ZP present.
2. **Training seeds.** The team rules want at least 3 seeds for learning results, and a trial count with a confidence interval for robot trials. Three seeds per model means 120 `quality` trials instead of 40. Draft: one seed per model for the headline result, and more seeds only if time allows. Record the choice in `decisions.md`.
3. **The `partial` rule** (D5) and **Trackio or W&B** (D2).
4. **Week numbering** (section 1).
5. **`PLAN.md`** is the scaffold's single-person checklist. Replace it with this file once this plan is approved?
6. **Second scorer.** Should someone other than SP score a blind subset (for example 10 trials) to check that the rubric gives the same answer? Optional.
