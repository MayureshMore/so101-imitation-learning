# Status

The lead (ZP) updates this before each weekly sync. This first version was drafted by MM on
2026-11-29 during team setup; ZP should check it.

## As of 2026-11-29

### Done
- Repo scaffold on `main` (`eb43a7e`): docs, scripts, `eval/evaltool.py` with tests.
- LeRobot v0.7.0 installed on Mayuresh's machine (conda env `lerobot`). The `teleop` and `record` script arguments parse in v0.7.0. No motor commands were sent.
- Team setup PR prepared on `zp/chore/team-setup` (not pushed yet).

### Next
- Merge the team setup PR.
- Approve plan v2 in `docs/plan.md`, then create the issues.
- Week 3 per the plan: ZP builds and calibrates the arms; MM splits `evaltool`, adds provenance and proves the Colab pipeline; SP freezes the protocol, writes the scoring guide and designs the generalization changes.

### Blockers
- Team placeholders not filled: `<github-org>`. `<hf-org>` is `MSZ-Robotics` (D4); `<wandb-team>` isn't needed while D2 uses Trackio.
- Decisions D1–D10 are proposed in plan v2 and wait for the lead.
- ZP and SP have repo invitations with write access (sent 2026-11-29). `CODEOWNERS` review requests work once they accept.
- Hardware state (parts, arms, power supplies): TODO, ZP to fill in.

### Risks
- LeRobot v0.7.0 changed recording, evaluation and tracking. The scripts on `main` predate that; updates are parked until owners take them (see `docs/handoff.md`).
- The `train` and `eval` script arguments have not been checked against v0.7.0 yet.
- 20 trials per condition only detect large differences (D6).
- The repo is public under Mayuresh's personal GitHub account, not the team org.
