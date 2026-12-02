# P1 plan

**Status:** v3, the restructure accepted on #1 by ZP and SP on 2026-12-01 (D12) · v2 drafted by MM on 2026-11-29 · lead: ZP

This replaces the scaffold's single-person checklist and the first draft of this file. Each
task in section 6 is a GitHub issue (#1–#27, plus #35). The ID column shows each task's issue
number. Issue titles start with the plan ID, for example `[ZP-1]`.

**What changed in v3 (D12):** SP trains both models (MM-5), does a practice run first (SP-9),
and operates every trial (ZP-9, ZP-10) with ZP at the arm as safety supervisor. MM writes the
README and video (ZP-11) and the weekly `docs/STATUS.md`. The reviewer who approves a routine
PR merges it; ZP keeps the plan and decision PRs. MM-6 stays with MM unless P2's
`demo-qc scan` is ready by the end of week 4, in which case it goes to SP. Plan IDs keep
their old prefixes, so links and commit messages don't break; section 6 lists each task under
its new owner.

## 1. Goal and scope

Teleoperate an SO-101 arm to record pick-and-place demos, train ACT policies on them with
LeRobot v0.7.0, and measure on the real robot how demo quality changes the success rate.

**Deliverables**

- Two datasets on the Hub: 50 clean and 50 sloppy demos.
- Two ACT models, each with a model card.
- 100 trials scored from video: 40 for the `quality` experiment and 60 for `generalization`.
- `results/RESULTS.md`, the failure analysis, and a README with a GIF and a 60–90 s video.
- A P2 QC scan of both datasets, compared with the flaws logged while recording.

**Out of scope:** the `data_scale` and `policy` experiments, multiple training seeds, and the
optional "fix the top failure, re-record, retrain" loop. Any of these comes back only if
the lead adds it after week 5.

## 2. Decisions this plan makes

Each one is written up in `docs/decisions.md` as **Proposed**. Approving this plan means the
lead marks them Accepted.

| ID | Decision |
|---|---|
| D1 | LeRobot v0.7.0 (commit `410c095e`), Python 3.12 |
| D2 | Training logs to **Trackio** (built into `lerobot-train` in v0.7.0), with the team's run-name pattern. MM raises a P1 note to the shared team rules at the weekly sync. |
| D3 | Trials run with `lerobot-rollout --strategy.type=episodic`, recording every trial to an eval dataset |
| D4 | Names as in section 5.1 |
| D5 | Rubric as drafted. "Cube in the bowl, arm never returns home" is `partial`, with failure mode `no_return_home`. |
| D6 | Wilson 95% interval per condition; two-sided Fisher exact test between conditions |
| D7 | **One training seed per model** (seed 1000), same config for both. The README states this limitation. |
| D8 | **ZP operates the arm** in every trial and fills `video_ref`; **SP scores every trial** from its video afterwards; **MM rescores a random 10 trials per experiment** without seeing SP's scores, and reports agreement |
| D9 | Two experiments: `quality` (`clean50` vs `sloppy50`, 20 trials each) and `generalization` (`act_clean50` under `normal`, `lighting`, `bowl_moved`, 20 trials each). Conditions are interleaved within each experiment. |
| D10 | Trial time limit = 1.5 × the longest kept clean demo, rounded up to the next 5 s. Set after the clean set is recorded, before the first trial. |
| D12 | **Restructure (v3):** SP trains both models and operates every trial, with ZP at the arm as safety supervisor (amends D8); MM writes the README, video and STATUS; approving reviewers merge routine PRs; a workstream owner accepts decisions that only affect their own workstream. Accepted by ZP and SP on #1. |

Why D7 and D8: trials at the arm are the bottleneck, and only ZP can be there. A second seed
would double the `quality` trials. ZP has to be present for every motor command anyway, so
ZP runs the trials, and scoring stays a separate step done from video.

D12 keeps ZP at the arm for every motor command, but SP operates. Scores still come only from
the video and the rubric, and MM's blind rescore measures how far the two scorers agree.

## 3. Who does what, week by week

This assumes week 3 starts on Monday 30 November 2026. Week 6 contains 24–25 December, so
the plan puts all arm time in weeks 3–5 and keeps week 6 for analysis and write-up.

| Week | ZP: arm and data (lead) | MM: pipeline, statistics and write-up | SP: protocol, training and evaluation |
|---|---|---|---|
| **3** · 30 Nov | Open the setup PR; record decisions (ZP-1). Label supplies, build both arms (ZP-2). Apply the v0.7.0 updates (ZP-3). Calibrate and check teleop (ZP-4). | Split `evaltool.py` (MM-1). Add provenance to results (MM-2). Update `train.sh` for v0.7.0 and Trackio (MM-3). Prove the Colab pipeline on a public dataset (MM-4). Pairing session with SP on the Colab notebook. Blind-score the SP-2 pilot. | Review the setup PR. Freeze the protocol (SP-1). Write the scoring guide and pilot it (SP-2). Design the generalization changes (SP-3). Pairing session with MM on the Colab notebook. |
| **4** · 7 Dec | Fix the scene and spots (ZP-5), with SP at the arm for the D11 measurements. SOP dry run (ZP-6). Record the clean set (ZP-7), then the sloppy set (ZP-8). | Review SP's training PR. Prepare the statistics and model cards. | D11 measurements at the arm with ZP. Practice run on `_practice` (SP-9). Train `act_clean50` as soon as the clean set is up, then `act_sloppy50` (MM-5). Update `eval.sh` and check it (SP-4). Set the time limit and generate both schedules (SP-5). QC scan (MM-6) if P2's scan is ready by the end of the week. |
| **5** · 14 Dec | Supervise both trial sessions at the arm. | Report the `quality` results; draft the model cards (MM-7). Rescore 10 `quality` trials on Tue 15 Dec, before the `generalization` session (MM-8). | Operate the 40 `quality` trials on Mon 14 Dec (ZP-9) and the 60 `generalization` trials on Wed 16 Dec (ZP-10). Score `quality` on Tue 15 Dec (SP-6). Start scoring `generalization` (SP-7). |
| **6** · 21 Dec | Review the README. | Report `generalization`; agreement for both experiments; final model cards (MM-7, MM-8). README and video (ZP-11). QC scan (MM-6) if it stayed with MM. | Finish scoring (SP-7). Failure analysis and GIFs (SP-8). |

Every week: MM updates `docs/STATUS.md` before the sync (D12). Everyone updates
`docs/handoff.md` at the end of each session and `CONTRIBUTIONS.md` in each PR.

## 4. Milestones

| # | Milestone | Done when | Week |
|---|---|---|---|
| M0 | Setup and plan merged | Setup PR and this plan PR merged; D1–D10 Accepted | 3 |
| M1 | Arm ready | Both arms built, supplies labelled, calibrated, 10 clean teleop picks in a row | 3 |
| M2 | Pipeline and protocol ready | MM-4 checkpoint loads; SP-1 accepted; `eval.sh` checked (SP-4) | 3–4 |
| M3 | Data on the Hub | Clean and sloppy sets uploaded with complete recording logs | 4 |
| M4 | Models trained | `act_clean50` and `act_sloppy50` on the Hub with `results/train/` records | 4–5 |
| M5 | All trials run | 100 trials recorded, every row with a `video_ref` | 5 (Mon 14 and Wed 16 Dec) |
| M6 | Results | Every trial scored; `RESULTS.md`, agreement and failure analysis committed | 6 |
| M7 | Write-up | README, video, model cards, `CONTRIBUTIONS.md` final | 6 |

Critical path: ZP-2 → ZP-4 → ZP-5 → ZP-6 → ZP-7 → MM-5 (SP) → ZP-9 (SP operates, ZP
supervises) → SP-6 → SP-8 → ZP-11 (MM). ZP's own part of it ends at ZP-8; from week 5 ZP is
needed at the arm, but not to drive it.

## 5. Interfaces

Merging this plan freezes these, so the three workstreams can work in parallel. A later
change needs a PR reviewed by the lead and every owner who uses the interface.

### 5.1 Names

| Thing | Name | Written by |
|---|---|---|
| Clean / sloppy / practice dataset | `MSZ-Robotics/so101_cube_to_bowl_clean`, `_sloppy`, `_practice` | ZP |
| Model | `MSZ-Robotics/act_clean50`, `MSZ-Robotics/act_sloppy50`; pipeline test `MSZ-Robotics/act_pipeline_test` | SP (MM for the pipeline test) |
| Eval dataset | `MSZ-Robotics/eval_<experiment>_<condition>`, e.g. `eval_quality_clean50`, `eval_generalization_lighting` | SP (during trials) |
| Trackio run | `<initials>-<run>-s<seed>`, initials of whoever trains, e.g. `sp-act_clean50-s1000` | Whoever trains |

Record and rollout commands pass `--dataset.no_stamp=true`, so names on the Hub match exactly.
`scripts/eval.sh` adds the `eval_` prefix itself.

### 5.2 Files in `results/`

**`recording_log.csv`**: ZP writes it; MM and SP read it. One row per recording attempt.

| Column | Meaning |
|---|---|
| `dataset` | Dataset name without the org, e.g. `so101_cube_to_bowl_clean` |
| `episode` | LeRobot episode index (from 0) for a kept episode; blank for a re-recorded attempt |
| `spot` | Cube spot 1–5 (`S3` is also accepted) |
| `kept` | `yes` or `redo` |
| `flaws` | Sloppy set only: `;`-separated tags from SOP §7 (`hesitation`, `regrasp`, `uneven_speed`, `approach_angle`, `path_detour`) |
| `duration_s` | Episode length in seconds |
| `notes` | Free text; the reason for every `redo` |

**`trials.csv`**: one row per trial, filled in three passes, each in its own PR.

| Columns | Filled by | When |
|---|---|---|
| `order`, `experiment`, `condition`, `trial`, `spot` | SP, with `evaltool schedule` | before the experiment |
| `video_ref` (`eval_<experiment>_<condition>#<episode>`) | SP, at the arm | during the session |
| `notes` for safety stops or redos | ZP, as safety supervisor, as each one happens | during the session |
| `outcome`, `failure_mode`, `duration_s` | SP, from the video only, without reading `notes` until the trial has an outcome | after the session |

**`rescore.csv`** (new): MM's second scores, with columns `order, outcome, failure_mode, notes`.
`evaltool` picks the 10 trials per experiment with a fixed seed. MM fills it without opening
SP's columns.

**`RESULTS.md`**: written only by `evaltool report`, never by hand.

**`train/<run>.json`** (new; MM's writer, one file per run by whoever trains): `commit`, `config_path`, `seed`, `dataset_repo_id`,
`dataset_revision`, `policy_repo_id`, `trackio_run`, `steps`, `date`, `ran_by`.

**`qc/<dataset>.csv`** (new; MM, or SP if MM-6 moves): P2's `demo-qc scan <repo_id>` output, unchanged. Its columns
are fixed by `robot-demo-qc/README.md`; P1 never adds columns.

Every file in `results/` records the commit SHA, config, seed, dataset repo ID and revision,
run ID and date.

### 5.3 Code and config

- `eval/` after MM-1: `schedule.py` (SP), `stats.py` (MM), `demos.py` (ZP), with `evaltool.py` as the shared command line. `KNOWN_MODES` lives in `schedule.py` and must match `docs/failure_analysis.md`.
- `scripts/config.sh` gets three labelled sections: hardware and recording (ZP), training and Trackio (MM), evaluation timing (SP).

### 5.4 At the arm

- ZP marks and measures spots S1–S5, with a photo `media/scene_top.jpg`. Schedules use 1–5.
- SP writes each generalization change so it can be repeated (for example, "bowl moved __ mm left"), then sets it up and measures it at the arm with ZP (D11).
- No motor command runs unless ZP is present and has confirmed the arm is clear and correctly powered. SP operates the arm only with ZP there.

## 6. Issues

### ZP: arm and data (`ws:arm-data`), plus lead work (`ws:lead`)

| ID | Task | Blocked by | Done when |
|---|---|---|---|
| ZP-1 · #1 | Open the setup PR; mark D1–D10 Accepted (or change them) in `decisions.md` | — | Setup PR merged; decisions updated |
| ZP-2 · #2 | Label both power supplies with their measured voltage; build both arms; set motor IDs | parts on hand | Voltages on supplies, arm jacks and in NOTES.md; a photo per build stage in `media/build/` |
| ZP-3 · #7 | Apply MM's v0.7.0 patch to `docs/setup.md` and `scripts/record.sh`; rename the clean dataset in the SOP | ZP-1 | `record.sh` passes `--dataset.no_stamp=true`; argument check passes with no arm connected |
| ZP-4 · #9 | Calibrate both arms; check teleop | ZP-2 | Calibration files in `calibration/`; ports in `config.sh`; 10 clean picks in a row logged |
| ZP-5 · #11 | Tape the base, cameras and bowl; mark and measure S1–S5; set the camera indices | ZP-4 | `media/scene_top.jpg`; every `__` in SOP §2–3 filled |
| ZP-6 · #13 | SOP dry run: 5 practice episodes, replayed in the visualizer | ZP-3, ZP-5 | `_practice` dataset on the Hub; SOP v1 has no `__` left |
| ZP-7 · #15 | Record the clean set: 50 kept, 10 per spot | ZP-6, `MSZ-Robotics` membership | Every attempt logged; `evaltool demos` shows 10 per spot; dataset card names the recorder, date and commit |
| ZP-8 · #16 | Record the sloppy set: 50 episodes, about 10 per flaw tag, mixed across spots | ZP-7 | Same as ZP-7, plus tag counts |

From week 5, ZP is the safety supervisor at both trial sessions (ZP-9, ZP-10): ZP is
present for every motor command, calls every safety stop and redo, and writes it in `notes`
as it happens.

### MM: pipeline, statistics and write-up (`ws:training-stats`)

| ID | Task | Blocked by | Done when |
|---|---|---|---|
| MM-1 · #6 | Split `evaltool.py` into one module per owner (5.3) | setup PR | Same commands and output; tests pass; ZP and SP review |
| MM-2 · #10 | Provenance: `report` writes the commit SHA, input-file hash and date; writer for `results/train/<run>.json`; `rescore` subcommand picks the 10 trials | MM-1 | Tests cover all three |
| MM-3 · #8 | Update `scripts/train.sh` for v0.7.0 and Trackio; finish the argument check (it stalled while importing policies last time) | ZP-1 | Argument check passes; model card template updated |
| MM-4 · #12 | Colab notebook: short ACT run on the public `lerobot/svla_so101_pickplace` | MM-2, MM-3 | Runs top to bottom on a fresh Colab; Trackio run exists; `act_pipeline_test` loads in LeRobot; training time per 1k steps recorded in `results/train/` |
| MM-6 · #19 | Run P2's `demo-qc scan` on both datasets; compare its flags with the logged flaw tags. Goes to SP if P2's scan is ready by the end of week 4. | ZP-8, P2 M1 | Both `results/qc/` CSVs; comparison table made by a script |
| MM-7 · #25 | `evaltool report` after each experiment; model cards filled from `results/` only | SP-6 (then SP-7) | `RESULTS.md` committed; model cards on the Hub |
| MM-8 · #24 | Rescore 10 trials per experiment; report agreement with SP | ZP-9, ZP-10 to rescore; SP-6, SP-7 for the agreement | `rescore.csv` filled; agreement in `RESULTS.md` |
| ZP-11 · #27 | README: results table, "What failed and how I fixed it", GIF, 60–90 s video | MM-7, SP-8 | Every number links to a `results/` file; ZP reviews the README |

MM also writes `docs/STATUS.md` before each weekly sync (D12).

### SP: protocol, training and evaluation (`ws:protocol-analysis`)

| ID | Task | Blocked by | Done when |
|---|---|---|---|
| SP-1 · #3 | Freeze the trial protocol: rubric (D5), safety stops, reset procedure, the time-limit rule (D10) | — | `eval_protocol.md` v1 with no open questions; D5 Accepted |
| SP-2 · #4 | Scoring guide; pilot it on about 10 episodes of `lerobot/svla_so101_pickplace` | — | Final mode list in `failure_analysis.md`; rules for picking the first failure and timing `duration_s`; pilot notes (these are demos, so the pilot tests the procedure only) |
| SP-3 · #5 | Design the generalization changes: exact lighting change and bowl move, written so ZP can repeat them | — | `decisions.md` entry; ZP confirms they can be set up |
| SP-4 · #14 | Apply MM's v0.7.0 patch to `scripts/eval.sh` (`lerobot-rollout`) and check the eval dataset names | ZP-1, MM-4 | Argument check passes with `act_pipeline_test` and no arm connected |
| SP-5 · #17 | Set the time limit from the clean set (D10); generate the `quality` and `generalization` schedules | MM-1, SP-1, SP-3, ZP-7 | `EVAL_EPISODE_TIME_S` set; rows committed to `trials.csv`; seed in the commit message |
| SP-6 · #22 | Score the 40 `quality` trials from video | ZP-9 | Every row has `outcome`, `duration_s`, and `failure_mode` where needed; `report` runs with no errors |
| SP-7 · #23 | Score the 60 `generalization` trials from video | ZP-10 | Same as SP-6 |
| SP-8 · #26 | Failure analysis: fill `failure_analysis.md` from `RESULTS.md`; a GIF of each common mode in `media/gifs/` | MM-7, SP-7 | Each mode linked to evidence in `recording_log.csv` |
| SP-9 · #35 | Practice training run: a short ACT run on `_practice` with the config planned for MM-5 | ZP-6, MM-4, SP-4 | The model's `config.json` lists `observation.images.wrist` and `observation.images.front`; `CHECK_ONLY=1 scripts/eval.sh` passes with it; training time per 1k steps recorded (TODO(measure)) |
| MM-5 · #18 | Train `act_clean50`, then `act_sloppy50`, with the same config and seed | MM-4, SP-9, ZP-7, ZP-8 | Config in `configs/`; one `results/train/` JSON per run; both models on the Hub |
| ZP-9 · #20 | Operate the 40 `quality` trials on Mon 14 Dec, with ZP supervising | MM-5, SP-4, SP-5 | Every row has a `video_ref`; both eval datasets on the Hub |
| ZP-10 · #21 | Operate the 60 `generalization` trials on Wed 16 Dec, with ZP supervising | ZP-9, SP-3, SP-5 | Same as ZP-9 |

**Outside P1:** MM files an issue in `robot-demo-qc` for ZP's P2 workstream with what the
demo-quality prototype found on `lerobot/svla_so101_pickplace` (only after asking MM).

## 7. What can start now

- **Now, with no hardware:** ZP-1; MM-1, MM-2, MM-3; SP-1, SP-2, SP-3. ZP-2 as soon as the parts are on hand.
- **After decisions (ZP-1):** ZP-3; MM-3 → MM-4; then SP-4.
- **Waits on the arm:** ZP-4 to ZP-8; ZP-9 and ZP-10 (SP and ZP both at the arm).
- **Waits on data:** SP-9 (practice set), MM-5, MM-6 (also P2's M1), SP-5.
- **Waits on trials:** SP-6, SP-7, MM-7, MM-8, SP-8, ZP-11.

Load after D12: ZP 8 (ZP-1 to ZP-8) plus supervising two trial sessions; MM 8 (MM-1 to MM-4,
MM-6 to MM-8, ZP-11) plus STATUS; SP 12 (SP-1 to SP-9, MM-5, ZP-9, ZP-10), plus MM-6 if it
moves. ZP's tasks are spread over weeks 3–4, one at a time; MM and SP do their prep while ZP
builds and records.

## 8. Risks

| Risk | What we do |
|---|---|
| The arm build or calibration slips | Everything downstream moves by the same amount. MM and SP finish prep first. If the clean set isn't up by the end of week 4, `generalization` drops to `normal` + one change (40 trials). |
| Week 6 holidays | No arm time is planned in week 6. |
| P2's `demo-qc scan` isn't ready | MM-6 stays with MM and moves to week 6. If it's still not ready, the README says so. P1 doesn't build its own QC tool. |
| Colab GPU time or session limits | MM-4 measures training time first. TODO(measure) before setting the step count. |
| One seed per model | Reported as a limitation (D7). With 20 trials per condition, only large gaps are significant (D6). |
| Two people at the arm for the trials | SP operates and ZP supervises, so both must be there. The dates are fixed: Mon 14 and Wed 16 Dec. Week 6 has no arm time to fall back on. Recording stays with ZP alone. |
| SP's load peaks in week 5 | Two long sessions plus scoring. MM-6 stays with MM unless P2's scan is ready by the end of week 4. Raise anything else at the weekly sync. |
| The trial operator also scores (D12) | Scores come only from the video and the rubric. ZP's stops and redos are written during the session, and SP doesn't read `notes` until a trial has an outcome. MM's blind rescore measures agreement. |
