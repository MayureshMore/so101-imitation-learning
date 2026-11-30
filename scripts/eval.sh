#!/usr/bin/env bash
# Run a trained policy on the robot and save every trial as an episode of an eval dataset.
# Uses lerobot-rollout's episodic strategy: since LeRobot 0.7, lerobot-record only records
# teleoperation and no longer runs policies.
#
# Usage: scripts/eval.sh <policy> <eval_name> <num_trials> [extra lerobot-rollout flags]
#   <policy> is a Hub repo (user/act_clean50) or a local checkpoint folder.
#   scripts/eval.sh $HF_USER/act_clean50 act_clean50 5
#   scripts/eval.sh $HF_USER/act_clean50 act_clean50 5 --resume=true   # next block
#
# Start with the arm in the home pose. Between trials, the robot is held at the joint
# positions it had when the command started.
# Run trials in the order printed by `eval/evaltool.py schedule`, one block at a time.
# During the reset time, put the cube on the next scheduled spot.
#
# Keys:  →  end the trial once its outcome is clear, or end the reset early
#        ←  redo the trial: only for a setup mistake (cube on the wrong spot), never because the policy failed
#        Esc  stop and save
set -euo pipefail
source "$(dirname "$0")/config.sh"
require HF_USER FOLLOWER_PORT

policy="${1:?policy repo or checkpoint path}"
eval_name="${2:?eval dataset name, e.g. act_clean50}"
trials="${3:?number of trials in this block}"
shift 3
[[ "$eval_name" == eval_* ]] || eval_name="eval_$eval_name"   # LeRobot reserves eval_ for evaluation data

run lerobot-rollout \
  --strategy.type=episodic \
  --policy.path="$policy" \
  --robot.type=so101_follower \
  --robot.port="$FOLLOWER_PORT" \
  --robot.id="$FOLLOWER_ID" \
  --robot.cameras="$CAMERAS" \
  --display_data=true \
  --dataset.repo_id="$HF_USER/$eval_name" \
  --dataset.no_stamp=true \
  --dataset.num_episodes="$trials" \
  --dataset.single_task="$TASK" \
  --dataset.episode_time_s="$EVAL_EPISODE_TIME_S" \
  --dataset.reset_time_s="$RESET_TIME_S" \
  "$@"
