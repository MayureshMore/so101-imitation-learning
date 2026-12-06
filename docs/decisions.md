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

## D14. Arm hardware: Hiwonder SO-ARM101 Advanced kit

- **Date:** 2026-12-06 · **Proposed by:** MM · **Status:** Proposed (ZP accepts as lead, after the compatibility test on #2)
- **Decision:** P1 uses a Hiwonder SO-ARM101 "Advanced Kit", assembled, instead of a Seeed or Waveshare SO-101 kit with Feetech STS3215 servos. MM ordered it on Amazon (sold by Hiwonder-US, listed at $459.99). It arrives on 2026-12-14. The free return window closes on **2027-01-31**, so all the packaging is kept until the compatibility test on #2 has a result.
- **Who has the hardware:** none of the P1 hardware is on hand yet. ZP has none, and MM is ordering all of it; this kit is the first order. The hardware note of 30 Nov on #2 listed both kits and both power supplies as on hand, which wasn't the case.
- **What the listings say is in the box** (Amazon and RobotShop; #2 records what is actually there):
  - leader and follower arms, pre-assembled, with PLA printed parts;
  - 6× HX-10HM and 6× HX-30HM servos, Hiwonder's own magnetic-encoder bus servos; the follower's are listed as 12 V, high torque;
  - 2× Hiwonder BusLinker V3.0 USB servo boards, in place of the usual Feetech or Waveshare driver boards;
  - a 300K (480p) wide-angle camera on the gripper, and a 2MP (1080p) wide-angle camera on a spring-loaded desk stand (the stand is what the Advanced kit adds);
  - power adapters, a USB hub and cables (listed for Hiwonder's kits, not yet confirmed for this one).
- **Why:** it comes assembled and includes both cameras, so ZP-2 has no arm to build and no camera has to be bought separately.
- **The risk:** this isn't the arm that `docs/plan.md`, `docs/setup.md` and `scripts/` assume.
  - LeRobot v0.7.0 (D1) has motor drivers for Feetech, Dynamixel, Damiao and RobStride (`src/lerobot/motors/`), not Hiwonder. Its `so101_follower` and `so101_leader` expect six `sts3215` servos at IDs 1–6, and the handshake on connect refuses a servo that answers with another model number.
  - Hiwonder's SO-ARM101 manual (docs.hiwonder.com) ships its own `lerobot.zip`: Python 3.10.18, `pip install -e ".[feetech]"`, the `so101_follower` and `so101_leader` types, `lerobot-calibrate`, and the older `python -m lerobot.teleoperate`, `python -m lerobot.record` and `src/lerobot/scripts/train.py`. That suggests the HX servos answer the Feetech protocol, but it doesn't confirm it, and it says nothing about v0.7.0.
- **Compatibility test (on #2):** ZP runs it when the kit arrives, with the arm clear and correctly powered. It starts with a read-only probe, because `lerobot-calibrate` writes to the servos before it shows a single position: the SO-101 `connect()` runs `configure()` (return delay, acceleration and operating mode, plus PID and the gripper's torque limits on the follower), and calibration then writes homing offsets and position limits. `lerobot-setup-motors` isn't run at all: it rewrites each servo's ID and baud rate in EEPROM, and the arms ship configured.
- **If the probe or the calibration fails**, in this order:
  1. **A:** return the kit by 2027-01-31 and buy the Seeed SO-ARM101 Pro. D1 and every script stay as they are.
  2. **B:** use Hiwonder's `lerobot.zip` and adapt our scripts to it. That gives up D1 (v0.7.0, Python 3.12) and D3 (`lerobot-rollout`), so both need new entries.
  3. **C:** write an out-of-tree LeRobot plugin for the HX servos on the BusLinker board, so we stay on v0.7.0. LeRobot imports installed packages whose names start with `lerobot_robot_` or `lerobot_teleoperator_` (`register_third_party_plugins`). This is a driver project (protocol, register map, calibration, tests), not a quick fix, and no workstream covers it yet.
- **Cameras:** the kit's 1080p camera on its stand is the front camera, in place of the plan to use an old phone. The kit's 480p gripper camera is the wrist camera. Both record at 640×480 and 30 fps (`scripts/config.sh`). The front camera still has to sit at a taped mark (SOP §2), so the spring stand is locked in one position and its base is taped down.
- **Schedule:** P1 stays paused until P2 and P5 ship. Until 2027-01-31, the compatibility test is the only P1 hardware task, so the trial dates in D12 (14 and 16 Dec) are dropped. New dates come in a later entry, once the arm has passed.
- **Consequences:** if the test passes, ZP-2 becomes "unbox, check the contents, label the supplies, check the servo IDs", and the files listed on #2 change wording; they're in ZP's workstream, so ZP edits them. Each step's outcome is added to this entry.
