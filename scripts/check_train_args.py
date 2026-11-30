"""Check lerobot-train arguments without training.

`CHECK_ONLY=1 scripts/train.sh ...` runs this with the exact flags it would pass to
lerobot-train. It parses them with the same parser and runs the same validation that
lerobot-train runs before it touches any data, then prints the settings that matter for
our runs. Nothing is downloaded, trained or pushed.

Needs LeRobot v0.7.0 installed (decision D1).
"""

# No `from __future__ import annotations` here: LeRobot's parser reads the type hint of
# check()'s argument at run time, and that import would turn it into a plain string.
import lerobot.policies  # noqa: F401  registers the policy types (act, diffusion, ...) as lerobot-train does
from lerobot.configs import parser
from lerobot.configs.train import TrainPipelineConfig
from lerobot.utils.import_utils import register_third_party_plugins


@parser.wrap()
def check(cfg: TrainPipelineConfig) -> None:
    cfg.validate()
    policy = cfg.policy
    rows = [
        ("dataset", cfg.dataset.repo_id),
        ("dataset revision", cfg.dataset.revision or "LeRobot default (codebase version tag)"),
        ("policy", policy.type if policy else None),
        ("device", getattr(policy, "device", None)),
        ("model repo", getattr(policy, "repo_id", None)),
        ("push to Hub", getattr(policy, "push_to_hub", None)),
        ("output dir", cfg.output_dir),
        ("seed", cfg.seed),
        ("steps", cfg.steps),
        ("batch size", cfg.batch_size),
        ("trackio", f"enable={cfg.trackio.enable} project={cfg.trackio.project}"),
        ("trackio run", cfg.trackio.run_name),
        ("trackio space", cfg.trackio.space_id or "none (local database)"),
    ]
    width = max(len(name) for name, _ in rows)
    print("lerobot-train arguments are valid:")
    for name, value in rows:
        print(f"  {name:<{width}}  {value}")


if __name__ == "__main__":
    register_third_party_plugins()
    check()
