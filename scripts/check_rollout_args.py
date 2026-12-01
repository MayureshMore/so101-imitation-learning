"""Check lerobot-rollout arguments without an arm.

`CHECK_ONLY=1 scripts/eval.sh ...` runs this with the exact flags it would pass to
lerobot-rollout. It parses them with the same parser and config class lerobot-rollout uses,
which also loads the policy's config from `--policy.path`. Then it stops before connecting to
anything: no port is opened, no camera is read, no policy weights are loaded and no dataset
folder is created.

It also compares the robot's camera names with the image inputs the policy was trained on,
using the same rule lerobot-rollout applies after it connects to the robot. A mismatch is
reported here, before any arm time is spent.

Needs LeRobot v0.7.0 installed (decision D1).
"""

# No `from __future__ import annotations` here: LeRobot's parser reads the type hint of
# check()'s argument at run time, and that import would turn it into a plain string.
import copy

from lerobot.configs import parser

# Importing the CLI module registers every robot, camera and strategy choice it accepts.
from lerobot.scripts.lerobot_rollout import RolloutConfig
from lerobot.utils.import_utils import register_third_party_plugins


@parser.wrap()
def check(cfg: RolloutConfig) -> None:
    ds = cfg.dataset
    # What the dataset will be called on the Hub. stamp_repo_id() is what a new recording
    # calls; it does nothing when no_stamp is set.
    final = copy.deepcopy(ds)
    if not cfg.resume:
        final.stamp_repo_id()

    prefix = "observation.images."
    robot_cams = {f"{prefix}{k}" for k in cfg.robot.cameras}
    policy_cams = {k for k in cfg.policy.input_features if k.startswith(prefix)}

    rows = [
        ("strategy", cfg.strategy.type),
        ("policy", f"{cfg.policy.type} from {cfg.policy.pretrained_path}"),
        ("robot", f"{cfg.robot.type} id={cfg.robot.id} port={cfg.robot.port}"),
        ("robot cameras", ", ".join(f"{k}={v.index_or_path}" for k, v in cfg.robot.cameras.items()) or "none"),
        ("policy cameras", ", ".join(sorted(k.removeprefix(prefix) for k in policy_cams)) or "none"),
        ("rename map", cfg.rename_map or "none"),
        ("dataset", ds.repo_id),
        ("no_stamp", ds.no_stamp),
        ("name on the Hub", final.repo_id),
        ("resume", cfg.resume),
        ("trials", ds.num_episodes),
        ("task", ds.single_task),
        ("episode time (s)", ds.episode_time_s),
        ("reset time (s)", ds.reset_time_s),
        ("fps", ds.fps),
        ("push to Hub", ds.push_to_hub),
    ]
    width = max(len(name) for name, _ in rows)
    print("lerobot-rollout arguments are valid:")
    for name, value in rows:
        print(f"  {name:<{width}}  {value}")

    if cfg.strategy.type != "episodic":
        raise SystemExit(f"strategy is {cfg.strategy.type}; trials need --strategy.type=episodic (D3)")
    if final.repo_id != ds.repo_id:
        raise SystemExit(f"dataset name would change to {final.repo_id}; pass --dataset.no_stamp=true")
    # Same rule lerobot-rollout applies once the robot is connected (rollout/context.py in
    # v0.7.0): with no rename map, one camera set must contain the other.
    if not cfg.rename_map and not (policy_cams <= robot_cams or robot_cams <= policy_cams):
        raise SystemExit(
            f"camera mismatch: the policy expects {sorted(policy_cams)}, the robot sends {sorted(robot_cams)}. "
            "lerobot-rollout would stop here at the arm. Train on this robot's camera names, "
            "or map them with --rename_map."
        )


if __name__ == "__main__":
    register_third_party_plugins()
    check()
