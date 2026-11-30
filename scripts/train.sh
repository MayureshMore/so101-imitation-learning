#!/usr/bin/env bash
# Train a policy on <HF_USER>/<dataset_name>, log curves to Trackio and push the model to
# <HF_USER>/<run_name>. Run it on a GPU machine (Colab, Kaggle) after `hf auth login`.
#
# Usage: scripts/train.sh <dataset_name> <run_name> [policy_type] [extra lerobot-train flags]
#   scripts/train.sh so101_cube_to_bowl act_clean50
#   scripts/train.sh so101_cube_to_bowl_sloppy act_sloppy50
#   scripts/train.sh so101_cube_to_bowl diffusion_clean50 diffusion
#   scripts/train.sh so101_cube_to_bowl act_clean10 act --dataset.episodes='[0,1,2,3,4,5,6,7,8,9]'
#
# Keep steps, batch size and seed the same across runs you plan to compare.
#
# LeRobot 0.7 replaced Weights & Biases with Trackio. Set TRACKIO_SPACE (e.g. you/so101-training)
# to log to a Hugging Face Space: you get a public link to the curves, and the runs survive a
# Colab session ending. Without it, runs go to a local database; view them with `trackio show`.
set -euo pipefail
source "$(dirname "$0")/config.sh"
require HF_USER

dataset="${1:?dataset name, e.g. so101_cube_to_bowl}"
run_name="${2:?run name, e.g. act_clean50}"
shift 2
policy="act"
if [[ $# -gt 0 && "$1" != --* ]]; then
  policy="$1"
  shift
fi

tracking=(--trackio.enable=true --trackio.project="$TRACKIO_PROJECT")
[[ -n "${TRACKIO_SPACE:-}" ]] && tracking+=(--trackio.space_id="$TRACKIO_SPACE")

run lerobot-train \
  --dataset.repo_id="$HF_USER/$dataset" \
  --policy.type="$policy" \
  --policy.device="$DEVICE" \
  --policy.repo_id="$HF_USER/$run_name" \
  --output_dir="outputs/train/$run_name" \
  --job_name="$run_name" \
  --seed="${SEED:-1000}" \
  "${tracking[@]}" \
  "$@"
