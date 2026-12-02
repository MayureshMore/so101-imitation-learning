---
library_name: lerobot
pipeline_tag: robotics
tags: [lerobot, act, so101, imitation-learning]
datasets: [MSZ-Robotics/so101_cube_to_bowl_clean]
license: apache-2.0
---

<!--
The layout of each model's Hub card. Don't fill the Xs by hand: `evaltool model-card` writes
the card from the files in the GitHub repo, and a test checks that its sections match this file.
  training rows      results/train/<run>.json (written by `evaltool train-record`) and its config
  result rows        results/trials.csv and results/rescore.csv (as in `evaltool report`)
  episode count      results/recording_log.csv
For example:
  python eval/evaltool.py model-card results/train/act_clean50.json --experiment quality \
      --condition clean50 --generalization generalization --out results/model_cards/act_clean50.md
  python eval/evaltool.py model-card results/train/act_sloppy50.json --experiment quality \
      --condition sloppy50 --out results/model_cards/act_sloppy50.md
Then upload it as the model repo's README.md:
  hf upload <hf-org>/act_clean50 results/model_cards/act_clean50.md README.md
-->

# ACT policy: SO-101 cube to bowl

An ACT (Action Chunking Transformer) policy trained with LeRobot on 50 teleoperated demos.
It picks a cube from one of 5 marked spots and drops it in a bowl.

## Result

**X/20 successful trials (X%, Wilson 95% CI X–X%)** on the real robot.

| Outcome | Trials |
|---|---|
| Success | X |
| Partial (grasped, but the task was not finished) | X |
| Fail | X |

Evaluation: 20 trials, 4 per cube spot, in randomised order, each scored from its video with a
fixed rubric. A second person rescored 10 trials without seeing the first scores; they agreed on
X of 10. Protocol, raw trial data and the provenance of every number: GITHUB_REPO_URL.

## Training

| | |
|---|---|
| Dataset | [MSZ-Robotics/so101_cube_to_bowl_clean](https://huggingface.co/datasets/MSZ-Robotics/so101_cube_to_bowl_clean) at revision X, 50 episodes, wrist + front camera |
| Policy | ACT, LeRobot v0.7.0 (commit `410c095e`) |
| Steps / batch size | X / X |
| Seed | 1000 (one training run per model) |
| Hardware | X GPU, X min per 1k steps |
| Trained by, date | X, X |
| Code commit | X (training record: `results/train/X.json`) |
| Training curves | Trackio run `X`, in a local Trackio database kept outside git (D2: no Space) |

## Use

Run it with `lerobot-rollout` (LeRobot v0.7.0). The robot, camera names and resolution must
match training. Record to your own dataset: without `--dataset.no_stamp`, LeRobot adds a
timestamp to its name, so a rerun never writes into an earlier one.

```bash
lerobot-rollout --strategy.type=episodic --policy.path=MSZ-Robotics/act_clean50 \
  --robot.type=so101_follower --robot.port=<port> --robot.id=<id> \
  --robot.cameras="<same camera names and resolution as training>" \
  --dataset.repo_id=<your-org>/eval_act_clean50 \
  --dataset.num_episodes=20 --dataset.single_task="Put the cube in the bowl"
```

## Limitations

- Trained once, with one seed. Part of any difference from the sloppy-demo model could be
  seed-to-seed variation.
- Trained on one scene: one table, fixed lighting, one cube, bowl in a fixed spot. The
  generalization trials (lighting change, bowl moved) measure how much a change costs: X.
- Camera names, resolution and placement must match training.
- Most common failure: X (X of X failed trials). See the failure analysis in the GitHub repo.
