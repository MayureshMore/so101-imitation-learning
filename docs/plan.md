# P1 plan

**Status:** v2, approved by MM on 2026-11-29; the lead accepts it by merging the plan PR (ZP-1) · drafted by MM on 2026-11-29 · lead: ZP

This replaces the scaffold's single-person checklist and the first draft of this file. MM
approved it on 2026-11-29, and each task in section 6 is a GitHub issue (#1–#27). The
ID column shows each task's issue number. Issue titles start with the plan ID, for example `[ZP-1]`.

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

Why D7 and D8: trials at the arm are the bottleneck, and only ZP can be there. A second seed
would double the `quality` trials. ZP has to be present for every motor command anyway, so
ZP runs the trials, and scoring stays a separate step done from video.

## 3. Who does what, week by week

This assumes week 3 starts on Monday 30 November 2026. Week 6 contains 24–25 December, so
the plan puts all arm time in weeks 3–5 and keeps week 6 for analysis and write-up.

| Week | ZP: arm and data (lead) | MM: training and statistics | SP: protocol and analysis |
|---|---|---|---|
| **3** · 30 Nov | Open the setup PR; record decisions (ZP-1). Label supplies, build both arms (ZP-2). Apply the v0.7.0 updates (ZP-3). Calibrate and check teleop (ZP-4). | Split `evaltool.py` (MM-1). Add provenance to results (MM-2). Update `train.sh` for v0.7.0 and Trackio (MM-3). Prove the Colab pipeline on a public dataset (MM-4). | Review the setup PR. Freeze the protocol (SP-1). Write the scoring guide and pilot it (SP-2). Design the generalization changes (SP-3). |
| **4** · 7 Dec | Fix the scene and spots (ZP-5). SOP dry run (ZP-6). Record the clean set (ZP-7), then the sloppy set (ZP-8). | Train `act_clean50` as soon as the clean set is up, then `act_sloppy50` (MM-5). Scan both datasets with P2's QC tool (MM-6). | Update `eval.sh` and check it against MM-4's checkpoint (SP-4). Set the time limit and generate both schedules (SP-5). |
| **5** · 14 Dec | Run the 40 `quality` trials (ZP-9), then the 60 `generalization` trials (ZP-10). | Report the `quality` results; draft the model card (MM-7). Rescore 10 `quality` trials (MM-8). | Score the `quality` trials (SP-6). Start scoring `generalization` (SP-7). |
| **6** · 21 Dec | Assemble the README and video (ZP-11). Update STATUS. | Report `generalization`; agreement for both experiments; final model card (MM-7, MM-8). | Finish scoring (SP-7). Failure analysis and GIFs (SP-8). |

Every week: ZP updates `docs/STATUS.md` before the sync. Everyone updates `docs/handoff.md`
at the end of each session and `CONTRIBUTIONS.md` in each PR.

## 4. Milestones

| # | Milestone | Done when | Week |
|---|---|---|---|
| M0 | Setup and plan merged | Setup PR and this plan PR merged; D1–D10 Accepted | 3 |
| M1 | Arm ready | Both arms built, supplies labelled, calibrated, 10 clean teleop picks in a row | 3 |
| M2 | Pipeline and protocol ready | MM-4 checkpoint loads; SP-1 accepted; `eval.sh` checked (SP-4) | 3–4 |
| M3 | Data on the Hub | Clean and sloppy sets uploaded with complete recording logs | 4 |
| M4 | Models trained | `act_clean50` and `act_sloppy50` on the Hub with `results/train/` records | 4–5 |
| M5 | All trials run | 100 trials recorded, every row with a `video_ref` | 5 |
| M6 | Results | Every trial scored; `RESULTS.md`, agreement and failure analysis committed | 6 |
| M7 | Write-up | README, video, model cards, `CONTRIBUTIONS.md` final | 6 |

Critical path: ZP-2 → ZP-4 → ZP-5 → ZP-6 → ZP-7 → MM-5 → ZP-9 → SP-6 → SP-8 → ZP-11.

## 5. Interfaces

Merging this plan freezes these, so the three workstreams can work in parallel. A later
change needs a PR reviewed by the lead and every owner who uses the interface.

### 5.1 Names

| Thing | Name | Written by |
|---|---|---|
| Clean / sloppy / practice dataset | `MSZ-Robotics/so101_cube_to_bowl_clean`, `_sloppy`, `_practice` | ZP |
| Model | `MSZ-Robotics/act_clean50`, `MSZ-Robotics/act_sloppy50`; pipeline test `MSZ-Robotics/act_pipeline_test` | MM |
| Eval dataset | `MSZ-Robotics/eval_<experiment>_<condition>`, e.g. `eval_quality_clean50`, `eval_generalization_lighting` | ZP (during trials) |
| Trackio run | `<initials>-<run>-s<seed>`, e.g. `mm-act_clean50-s1000` | MM |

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
| `video_ref` (`eval_<experiment>_<condition>#<episode>`), `notes` for safety stops or redos | ZP | during the session |
| `outcome`, `failure_mode`, `duration_s` | SP, from the video | after the session |

**`rescore.csv`** (new): MM's second scores, with columns `order, experiment, video_ref, outcome,
failure_mode, notes`. `evaltool rescore` picks the 10 trials per experiment with a fixed seed,
using only the run order, and fills in `order`, `experiment` and `video_ref`. The video reference
is copied in so MM never has to open `trials.csv` and see SP's scores. (Changed in #10; the first
version of this plan had only `order, outcome, failure_mode, notes`.)

**`RESULTS.md`**: written only by `evaltool report`, never by hand. It starts with a provenance
table: code commit (flagged if there were uncommitted changes), input file and its SHA-256, and
the UTC time.

**`train/<run>.json`** (new; MM): written by `evaltool train-record`. Fields: `run`, `commit`,
`uncommitted_changes`, `config_path`, `seed`, `dataset_repo_id`, `dataset_revision`,
`policy_repo_id`, `trackio_run`, `steps`, `date`, `ran_by`, and `extra` for other measured
values, such as training time per 1k steps. The commit and date are filled in automatically.

**`qc/<dataset>.csv`** (new; MM): P2's `demo-qc scan <repo_id>` output, unchanged. Its columns
are fixed by `robot-demo-qc/README.md`; P1 never adds columns.

Every file in `results/` records the commit SHA, config, seed, dataset repo ID and revision,
run ID and date.

### 5.3 Code and config

- `eval/` after MM-1: `schedule.py` (SP), `stats.py` (MM), `demos.py` (ZP), with `evaltool.py` as the shared command line. `KNOWN_MODES` lives in `schedule.py` and must match `docs/failure_analysis.md`.
- `scripts/config.sh` gets three labelled sections: hardware and recording (ZP), training and Trackio (MM), evaluation timing (SP).

### 5.4 At the arm

- ZP marks and measures spots S1–S5, with a photo `media/scene_top.jpg`. Schedules use 1–5.
- SP writes each generalization change so it can be repeated (for example, "bowl moved __ mm left"). ZP sets it up.
- No motor command runs unless ZP is present and has confirmed the arm is clear and correctly powered.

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
| ZP-9 · #20 | Run the 40 `quality` trials | MM-5, SP-4, SP-5 | Every row has a `video_ref`; both eval datasets on the Hub |
| ZP-10 · #21 | Run the 60 `generalization` trials | ZP-9, SP-3, SP-5 | Same as ZP-9 |
| ZP-11 · #27 | README: results table, "What failed and how I fixed it", GIF, 60–90 s video | MM-7, SP-8 | Every number links to a `results/` file |

### MM: training and statistics (`ws:training-stats`)

| ID | Task | Blocked by | Done when |
|---|---|---|---|
| MM-1 · #6 | Split `evaltool.py` into one module per owner (5.3) | setup PR | Same commands and output; tests pass; ZP and SP review |
| MM-2 · #10 | Provenance: `report` writes the commit SHA, input-file hash and date; writer for `results/train/<run>.json`; `rescore` subcommand picks the 10 trials | MM-1 | Tests cover all three |
| MM-3 · #8 | Update `scripts/train.sh` for v0.7.0 and Trackio; finish the argument check (it stalled while importing policies last time) | ZP-1 | Argument check passes; model card template updated |
| MM-4 · #12 | Colab notebook: short ACT run on the public `lerobot/svla_so101_pickplace` | MM-2, MM-3 | Runs top to bottom on a fresh Colab; Trackio run exists; `act_pipeline_test` loads in LeRobot; training time per 1k steps recorded in `results/train/` |
| MM-5 · #18 | Train `act_clean50`, then `act_sloppy50`, with the same config and seed | MM-4, ZP-7, ZP-8 | Config in `configs/`; one `results/train/` JSON per run; both models on the Hub |
| MM-6 · #19 | Run P2's `demo-qc scan` on both datasets; compare its flags with the logged flaw tags | ZP-8, P2 M1 | Both `results/qc/` CSVs; comparison table made by a script |
| MM-7 · #25 | `evaltool report` after each experiment; model cards filled from `results/` only | SP-6 (then SP-7) | `RESULTS.md` committed; model cards on the Hub |
| MM-8 · #24 | Rescore 10 trials per experiment; report agreement with SP | ZP-9, ZP-10 to rescore; SP-6, SP-7 for the agreement | `rescore.csv` filled; agreement in `RESULTS.md` |

### SP: protocol and analysis (`ws:protocol-analysis`)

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

**Outside P1:** MM files an issue in `robot-demo-qc` for ZP's P2 workstream with what the
demo-quality prototype found on `lerobot/svla_so101_pickplace` (only after asking MM).

## 7. What can start now

- **Now, with no hardware:** ZP-1; MM-1, MM-2, MM-3; SP-1, SP-2, SP-3. ZP-2 as soon as the parts are on hand.
- **After decisions (ZP-1):** ZP-3; MM-3 → MM-4; then SP-4.
- **Waits on the arm:** ZP-4 to ZP-10.
- **Waits on data:** MM-5, MM-6 (also P2's M1), SP-5.
- **Waits on trials:** SP-6, SP-7, MM-7, MM-8, SP-8, ZP-11.

Load: ZP 11 (8 of them at the arm), MM 8, SP 8. ZP's tasks are spread over weeks 3–5, one
at a time; MM and SP do their prep while ZP builds and records.

## 8. Risks

| Risk | What we do |
|---|---|
| The arm build or calibration slips | Everything downstream moves by the same amount. MM and SP finish prep first. If the clean set isn't up by the end of week 4, `generalization` drops to `normal` + one change (40 trials). |
| Week 6 holidays | No arm time is planned in week 6. |
| P2's `demo-qc scan` isn't ready | MM-6 moves to week 6. If it's still not ready, the README says so. P1 doesn't build its own QC tool. |
| Colab GPU time or session limits | MM-4 measures training time first. TODO(measure) before setting the step count. |
| One seed per model | Reported as a limitation (D7). With 20 trials per condition, only large gaps are significant (D6). |
| One person at the arm | Only ZP can run hardware tasks. Trials and recording are batched into a few long sessions. |
