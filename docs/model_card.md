---
library_name: lerobot
pipeline_tag: robotics
tags: [lerobot, act, so101, imitation-learning]
datasets: [MSZ-Robotics/so101_cube_to_bowl_clean]
license: apache-2.0
---

<!--
Copy this into the README.md of the model repo on the Hub, and fill every X.
Every value comes from a file in the GitHub repo, never from memory:
  training rows      results/train/<run>.json (written by `evaltool train-record`)
  result rows        results/RESULTS.md (written by `evaltool report`)
  failure modes      docs/failure_analysis.md
For act_sloppy50, change the dataset to so101_cube_to_bowl_sloppy and the eval name to
eval_quality_sloppy50.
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
match training.

```bash
lerobot-rollout --strategy.type=episodic --policy.path=MSZ-Robotics/act_clean50 \
  --robot.type=so101_follower --robot.port=<port> --robot.id=<id> \
  --robot.cameras="<same camera names and resolution as training>" \
  --dataset.repo_id=<user>/eval_quality_clean50 --dataset.no_stamp=true \
  --dataset.num_episodes=20 --dataset.single_task="Put the cube in the bowl"
```

## Limitations

- Trained once, with one seed. Part of any difference from the sloppy-demo model could be
  seed-to-seed variation.
- Trained on one scene: one table, fixed lighting, one cube, bowl in a fixed spot. The
  generalization trials (lighting change, bowl moved) measure how much a change costs: X.
- Camera names, resolution and placement must match training.
- Most common failure: X (X of X failed trials). See the failure analysis in the GitHub repo.
