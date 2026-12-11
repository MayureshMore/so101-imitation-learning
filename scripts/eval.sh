#!/usr/bin/env bash
# Run a trained policy on the robot and save every trial as an episode of an eval dataset.
# Uses lerobot-rollout's episodic strategy (decision D3): since LeRobot 0.7, lerobot-record
# only records teleoperation and no longer runs policies.
#
# Usage: scripts/eval.sh <policy> <experiment>_<condition> <num_trials> [extra lerobot-rollout flags]
#   <policy> is a Hub repo (MSZ-Robotics/act_clean50) or a local checkpoint folder.
#   The second argument names the eval dataset (D4): MSZ-Robotics/eval_<experiment>_<condition>.
#   scripts/eval.sh $HF_USER/act_clean50 quality_clean50 5
#   scripts/eval.sh $HF_USER/act_clean50 quality_clean50 5 --resume=true   # next block
#   scripts/eval.sh $HF_USER/act_clean50 generalization_lighting 5
#
# Start with the arm in the home pose. With no teleop connected, the arm *moves* back to the
# joint positions it had when the command started: over 1 s at the start of every reset (after
# → or when a trial times out) and after ←, and over 3 s when Esc stops the run. Keep hands
# clear until it stops. For a collision or a caught cable, cut power; don't press a key.
# Run trials in the order printed by `eval/evaltool.py schedule`, one block at a time.
# During the reset time, put the cube on the next scheduled spot.
#
# Keys:  →  end the trial once its outcome is clear, or end the reset early
#        ←  redo the trial: only for a setup mistake, never for anything the policy did (redo rule in docs/eval_protocol.md)
#        Esc  stop and save
#
# --dataset.no_stamp=true keeps the name exactly as given. Without it, LeRobot 0.7 appends a
# date-time tag to every new dataset, which breaks --resume=true and the video_ref names.
#
# CHECK_ONLY=1 parses every flag exactly as lerobot-rollout would, loads the policy's config
# from the Hub, then stops before opening a port or creating a dataset folder. Use it to check
# the flags with no arm connected. It uses `python` from PATH; set PYTHON to use another interpreter.
set -euo pipefail
here="$(dirname "$0")"
source "$here/config.sh"
require HF_USER FOLLOWER_PORT

policy="${1:?policy repo or checkpoint path}"
eval_name="${2:?eval dataset name, e.g. quality_clean50}"
trials="${3:?number of trials in this block}"
shift 3
eval_name="${eval_name#eval_}"
case "$eval_name" in
  quality_?* | generalization_?*) ;;
  *)
    echo "eval.sh: '$eval_name' should be <experiment>_<condition>, e.g. quality_clean50 (decision D4)." >&2
    exit 1
    ;;
esac
eval_name="eval_$eval_name" # LeRobot reserves eval_ for evaluation data

args=(
  --strategy.type=episodic
  --policy.path="$policy"
  --robot.type=so101_follower
  --robot.port="$FOLLOWER_PORT"
  --robot.id="$FOLLOWER_ID"
  --robot.cameras="$CAMERAS"
  --display_data=true
  --dataset.repo_id="$HF_USER/$eval_name"
  --dataset.no_stamp=true
  --dataset.num_episodes="$trials"
  --dataset.single_task="$TASK"
  --dataset.episode_time_s="$EVAL_EPISODE_TIME_S"
  --dataset.reset_time_s="$RESET_TIME_S"
)

if [[ "${CHECK_ONLY:-0}" == 1 ]]; then
  run "${PYTHON:-python}" "$here/check_rollout_args.py" "${args[@]}" "$@"
else
  run lerobot-rollout "${args[@]}" "$@"
fi
