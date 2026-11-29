#!/usr/bin/env bash
# Teleoperate the follower with the leader, with the camera feeds on screen.
# Usage: scripts/teleop.sh [extra lerobot-teleoperate flags]
set -euo pipefail
source "$(dirname "$0")/config.sh"
require FOLLOWER_PORT LEADER_PORT

run lerobot-teleoperate \
  --robot.type=so101_follower \
  --robot.port="$FOLLOWER_PORT" \
  --robot.id="$FOLLOWER_ID" \
  --robot.cameras="$CAMERAS" \
  --teleop.type=so101_leader \
  --teleop.port="$LEADER_PORT" \
  --teleop.id="$LEADER_ID" \
  --display_data=true \
  "$@"
