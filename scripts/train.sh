#!/usr/bin/env bash
# Train a policy with lerobot-train (LeRobot v0.7.0), log the curves to Trackio and push the
# model to <HF_USER>/<run_name>. Run it on a GPU machine (Colab, Kaggle) after `hf auth login`.
#
# Usage: scripts/train.sh <dataset> <run_name> [policy_type] [extra lerobot-train flags]
#   <dataset> is a dataset name under HF_USER, or a full Hub repo id.
#   scripts/train.sh so101_cube_to_bowl_clean act_clean50 act --steps=20000 --batch_size=8 --save_freq=20000
#   scripts/train.sh so101_cube_to_bowl_sloppy act_sloppy50 act --steps=20000 --batch_size=8 --save_freq=20000
#   (20k steps is the proposed length in D13; use the same flags for both models.)
#   scripts/train.sh lerobot/svla_so101_pickplace act_pipeline_test act --steps=2000
#
# Keep the steps, batch size and seed the same across runs you compare (D7: seed 1000).
# Set the seed with SEED=, never --seed: the Trackio run name and the training record use SEED.
# The Trackio run is named <initials>-<run_name>-s<seed>, e.g. mm-act_clean50-s1000 (D2).
# Runs go to Trackio's local database (TRACKIO_DIR, or ~/.cache/huggingface/trackio). D2: no
# Space, because free Hugging Face orgs can't host one, so copy the database off Colab after
# each run and view it with `TRACKIO_DIR=<folder> trackio show --project <project>`.
# TRACKIO_SPACE stays empty unless a later decision adds a Space.
# Set DATASET_REVISION to a commit of the dataset repo to train on exactly that version.
#
# CHECK_ONLY=1 parses and validates the arguments the way lerobot-train does, then stops.
# Nothing is downloaded, trained or pushed, so it runs on a laptop with DEVICE=cpu.
# It uses `python` from PATH; set PYTHON to use another interpreter (the Colab notebook does).
set -euo pipefail
here="$(dirname "$0")"
source "$here/config.sh"
require HF_USER RAN_BY

dataset="${1:?dataset name or repo id, e.g. so101_cube_to_bowl_clean}"
run_name="${2:?run name, e.g. act_clean50}"
shift 2
policy="act"
if [[ $# -gt 0 && "$1" != --* ]]; then
  policy="$1"
  shift
fi

case "$RAN_BY" in
  MM | ZP | SP) ;;
  *)
    echo "config: RAN_BY must be MM, ZP or SP, not '$RAN_BY'." >&2
    exit 1
    ;;
esac
for arg in "$@"; do
  case "$arg" in
    --seed | --seed=*)
      echo "train.sh: set SEED=<n> instead of passing $arg; the Trackio run name uses SEED (now $SEED)." >&2
      exit 1
      ;;
  esac
done
[[ "$dataset" == */* ]] || dataset="$HF_USER/$dataset"
initials="$(printf '%s' "$RAN_BY" | tr '[:upper:]' '[:lower:]')"
trackio_run="$initials-$run_name-s$SEED"

args=(
  --dataset.repo_id="$dataset"
  --policy.type="$policy"
  --policy.device="$DEVICE"
  --policy.repo_id="$HF_USER/$run_name"
  --output_dir="outputs/train/$run_name"
  --job_name="$run_name"
  --seed="$SEED"
  --trackio.enable=true
  --trackio.project="$TRACKIO_PROJECT"
  --trackio.run_name="$trackio_run"
)
if [[ -n "${DATASET_REVISION:-}" ]]; then
  args+=(--dataset.revision="$DATASET_REVISION")
fi
if [[ -n "${TRACKIO_SPACE:-}" ]]; then
  args+=(--trackio.space_id="$TRACKIO_SPACE")
fi

if [[ "${CHECK_ONLY:-0}" == 1 ]]; then
  run "${PYTHON:-python}" "$here/check_train_args.py" "${args[@]}" "$@"
else
  run lerobot-train "${args[@]}" "$@"
fi
