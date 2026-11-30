# Shared settings for every script in this folder. The other scripts source this file;
# you don't run it yourself. Edit the values below once per machine.
#
# LeRobot renames flags between versions. If a script fails on a flag, check
# `lerobot-record --help` and fix it in the script, then note the change in NOTES.md.

# --- Hugging Face -------------------------------------------------------------
HF_USER="${HF_USER:-CHANGE_ME}"                 # your Hugging Face username

# --- Arms (ports from lerobot-find-port, ids from lerobot-calibrate) -----------
FOLLOWER_PORT="${FOLLOWER_PORT:-CHANGE_ME}"     # e.g. /dev/tty.usbmodem5A7A0123451
LEADER_PORT="${LEADER_PORT:-CHANGE_ME}"
FOLLOWER_ID="${FOLLOWER_ID:-zeel_follower}"
LEADER_ID="${LEADER_ID:-zeel_leader}"

# --- Cameras (indices from lerobot-find-cameras opencv) -----------------------
WRIST_CAM="${WRIST_CAM:-1}"
FRONT_CAM="${FRONT_CAM:-0}"
CAM_W="${CAM_W:-640}"
CAM_H="${CAM_H:-480}"
CAM_FPS="${CAM_FPS:-30}"

# --- Task and episode timing --------------------------------------------------
TASK="${TASK:-Put the cube in the bowl}"        # keep identical across every dataset
EPISODE_TIME_S="${EPISODE_TIME_S:-20}"          # max length of one demo
RESET_TIME_S="${RESET_TIME_S:-10}"              # time to move the cube to the next spot
EVAL_EPISODE_TIME_S="${EVAL_EPISODE_TIME_S:-30}"  # time limit for one evaluation trial

# --- Training and Trackio (MM) ------------------------------------------------
DEVICE="${DEVICE:-cuda}"                        # cuda on Colab/Kaggle, mps on Apple silicon
RAN_BY="${RAN_BY:-CHANGE_ME}"                   # who runs the training: MM, ZP or SP
SEED="${SEED:-1000}"                            # one seed per model, the same for every run (D7)
TRACKIO_PROJECT="${TRACKIO_PROJECT:-so101-imitation-learning}"  # named like the repo (D2)
TRACKIO_SPACE="${TRACKIO_SPACE:-}"              # optional HF Space for the curves, e.g. <hf-org>/so101-training

CAMERAS="{ wrist: {type: opencv, index_or_path: ${WRIST_CAM}, width: ${CAM_W}, height: ${CAM_H}, fps: ${CAM_FPS}}, front: {type: opencv, index_or_path: ${FRONT_CAM}, width: ${CAM_W}, height: ${CAM_H}, fps: ${CAM_FPS}}}"

# Stop with a clear message if a setting the calling script needs is still a placeholder.
require() {
  local var missing=0
  for var in "$@"; do
    if [[ -z "${!var:-}" || "${!var}" == "CHANGE_ME" ]]; then
      echo "config: set $var in scripts/config.sh (or export it) before running this." >&2
      missing=1
    fi
  done
  (( missing == 0 )) || exit 1
}

# Print the command, then run it, so the exact flags end up in your terminal history.
run() {
  printf '+'; printf ' %q' "$@"; printf '\n'
  "$@"
}
