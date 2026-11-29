#!/usr/bin/env bash
# Run a trained policy on the robot and save every trial as an episode of an eval dataset.
# LeRobot requires eval dataset names to start with "eval_"; this script adds the prefix.
#
# Usage: scripts/eval.sh <policy> <eval_name> <num_trials> [extra lerobot-record flags]
#   <policy> is a Hub repo (user/act_clean50) or a local checkpoint folder.
#   scripts/eval.sh $HF_USER/act_clean50 act_clean50 5
#   scripts/eval.sh $HF_USER/act_clean50 act_clean50 5 --resume=true   # next block
#
# Run trials in the order printed by `eval/evaltool.py schedule`, one block at a time.
# During the reset time, put the cube on the next scheduled spot and put the arm back home.
set -euo pipefail
source "$(dirname "$0")/config.sh"
require HF_USER FOLLOWER_PORT

policy="${1:?policy repo or checkpoint path}"
eval_name="${2:?eval dataset name, e.g. act_clean50}"
trials="${3:?number of trials in this block}"
shift 3
[[ "$eval_name" == eval_* ]] || eval_name="eval_$eval_name"

run lerobot-record \
  --robot.type=so101_follower \
  --robot.port="$FOLLOWER_PORT" \
  --robot.id="$FOLLOWER_ID" \
  --robot.cameras="$CAMERAS" \
  --display_data=true \
  --dataset.repo_id="$HF_USER/$eval_name" \
  --dataset.num_episodes="$trials" \
  --dataset.single_task="$TASK" \
  --dataset.episode_time_s="$EVAL_EPISODE_TIME_S" \
  --dataset.reset_time_s="$RESET_TIME_S" \
  --policy.path="$policy" \
  "$@"
