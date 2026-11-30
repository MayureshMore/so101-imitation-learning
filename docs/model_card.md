---
library_name: lerobot
pipeline_tag: robotics
tags: [lerobot, act, so101, imitation-learning]
datasets: [HF_USER/so101_cube_to_bowl]
license: apache-2.0
---

<!-- Copy this into the README.md of the model repo on the Hub, and fill every X. -->

# ACT policy: SO-101 cube to bowl

An ACT (Action Chunking Transformer) policy trained with LeRobot on 50 teleoperated demos.
It picks a cube from one of 5 marked spots and drops it in a bowl.

## Result

**X/20 successful trials (X%, 95% CI X–X%)** on the real robot.

| Outcome | Trials |
|---|---|
| Success | X |
| Partial (grasped, but the task was not finished) | X |
| Fail | X |

Evaluation: 20 trials, 4 per cube spot, in randomised order, each scored from video with a fixed
rubric. Protocol and raw trial data: GITHUB_REPO_URL.

## Training

| | |
|---|---|
| Dataset | [HF_USER/so101_cube_to_bowl](https://huggingface.co/datasets/HF_USER/so101_cube_to_bowl), 50 episodes, wrist + front camera |
| Policy | ACT, LeRobot v0.7.0 (commit 410c095e) |
| Steps / batch size | X / X |
| Chunk size | X |
| Hardware | X GPU, X hours |
| Training curves | Trackio Space link |

## Use

```bash
lerobot-rollout --strategy.type=episodic --policy.path=HF_USER/act_clean50 \
  --robot.type=so101_follower --robot.port=<port> --robot.id=<id> \
  --robot.cameras="<same camera names and resolution as training>" \
  --dataset.repo_id=<user>/eval_act_clean50 --dataset.no_stamp=true \
  --dataset.num_episodes=20 --dataset.single_task="Put the cube in the bowl"
```

## Limitations

- Trained on one scene: one table, fixed lighting, one cube, bowl in a fixed spot. Expect it to fail if any of these change.
- Camera names, resolution and placement must match training.
- Most common failure: X (X of X failed trials). See the failure analysis in the GitHub repo.
