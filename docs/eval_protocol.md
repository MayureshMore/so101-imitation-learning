# Evaluation protocol v1

Every number in the README comes from this protocol. It is frozen: it does not change during
an experiment, and any later change needs a new entry in [decisions.md](decisions.md).
The rubric is decision D5; who runs, scores and checks trials is D8; the experiments are D9;
the time limit is D10; the statistics are D6.

## Experiments

P1 runs two experiments (D9). The conditions in each are interleaved in the same session.

| Experiment id | Conditions | Policy | Question |
|---|---|---|---|
| `quality` | `clean50`, `sloppy50` | `act_clean50`, `act_sloppy50` | How much does demo quality change success? **(headline)** |
| `generalization` | `normal`, `lighting`, `bowl_moved` | `act_clean50` | How well does the policy handle scene changes it never saw? |

`lighting` and `bowl_moved` are defined exactly in [decisions.md](decisions.md) (D11, SP-3).
If the clean set is late, `generalization` drops to `normal` plus one change (D9).

## Scoring rubric

Score each trial from its video, not from memory.

| Outcome | Rule |
|---|---|
| `success` | The cube was grasped and lifted, ends up resting in the bowl, **and** the arm returns to the home pose, before the time limit. |
| `partial` | The cube was grasped and lifted, but the task was not finished: it missed the bowl, it was dropped, or the cube went in but the arm never returned home. |
| `fail` | The cube was never grasped and lifted, or the arm froze or timed out before the grasp. |

"Cube in the bowl, arm never returns home" is `partial`, with failure mode `no_return_home`
(D5). This keeps `success` strict without hiding that the main goal was reached.

A cube pushed or dragged into the bowl without being lifted is `fail`, with failure mode
`other` and `push_in` in `notes`, even if the arm then returns home. The task is pick and
place, so `success` needs a lift.

Every `partial` or `fail` trial gets exactly one **failure mode**: the first thing that went
wrong. The modes, the rule for picking the first failure, and how `duration_s` is timed from
the video are in [failure_analysis.md](failure_analysis.md).

## Who fills what

`results/trials.csv` has one row per trial. It is filled in three passes, each in its own PR (D8):

| Pass | Who | When | Columns |
|---|---|---|---|
| 1. Schedule | SP, with `evaltool schedule` | Before the experiment | `order`, `experiment`, `condition`, `trial`, `spot` |
| 2. Run | ZP, at the arm | During the session | `video_ref`, and `notes` for every safety stop or redo |
| 3. Score | SP, from the video | After the session | `outcome`, `failure_mode`, `duration_s` |

`video_ref` is the eval dataset and its episode index, `eval_<experiment>_<condition>#<episode>`,
for example `eval_quality_clean50#7`. The eval datasets are `MSZ-Robotics/eval_<experiment>_<condition>` (D4).

MM rescores 10 trials per experiment, picked by `evaltool rescore` from the run order only,
without seeing SP's scores. SP does not share scores for an experiment until MM has
rescored it. The reported results use SP's scores; `RESULTS.md` reports the agreement.

## Trial setup

- **20 trials per condition**, 4 at each cube spot S1–S5.
- **Same time limit for every trial** (D10): `EVAL_EPISODE_TIME_S` = 1.5 × the longest kept
  episode in the clean set, rounded up to the next 5 s. SP sets it in `scripts/config.sh` once
  the clean set is recorded (SP-5), and it doesn't change after that. The 30 s in
  `scripts/config.sh` is a placeholder; no trial runs until it is replaced.
- **Same scene, lighting and cube as the recording SOP**, except for the one change an
  experiment condition makes on purpose.
- **Before every trial:** arm at the home pose, cube centred on its scheduled spot, bowl inside its outline.
- **Do not touch the robot during a trial**, except for a safety stop.

### Run order and interleaving

Generate the schedule before the experiment. It appends rows to `results/trials.csv` with the
scoring columns blank:

```bash
python eval/evaltool.py schedule --experiment quality --conditions clean50 sloppy50 \
    --trials 20 --spots 5 --seed <seed> --append results/trials.csv
```

```bash
python eval/evaltool.py schedule --experiment generalization \
    --conditions normal lighting bowl_moved \
    --trials 20 --spots 5 --seed <seed> --append results/trials.csv
```

The seed goes in the commit message. The command prints the run order, which ZP follows at the arm:

- **A block** is one condition at all 5 spots, in random order.
- **A round** is one block of each condition. Rounds alternate which condition goes first:
  A B, then B A; with three conditions, A B C, then C B A.
- 20 trials per condition at 5 spots gives 4 rounds.

Interleaving means lighting drift and servo heat affect every condition equally, and random
spot order keeps spot effects apart from time-of-day effects.

### Running a block

ZP runs each block with `scripts/eval.sh`, which uses
`lerobot-rollout --strategy.type=episodic` (D3) and records every trial as one episode of the
eval dataset.

- The arm starts at the home pose. With no leader arm connected, `lerobot-rollout` **moves**
  the arm back to the joint positions it had when the command started, then holds it there:
  - over 1 s at the start of every reset phase (after →, or when a trial reaches the time limit);
  - over 1 s after ←;
  - over 3 s at shutdown, after Esc.

  So the arm doesn't need to be put back home by hand, and every trial starts from the same pose.
  Nothing checks the path on the way back.
- **Keep hands clear until the arm has stopped** after →, ← or Esc. The move happens at the
  start of the reset time, which is exactly when the cube gets placed.
- During the reset time, ZP puts the cube on the next scheduled spot.
- Keys:
  - **→** ends the trial once its outcome is clear, or ends the reset early;
  - **←** redoes the trial, only under the redo rule below;
  - **Esc** stops and saves.

### Redo rule

A redo (←) is allowed **only for a setup mistake**: the cube on the wrong spot, the bowl
outside its outline, or the arm not at home at the start. A fault counts as a setup mistake
only if it happens **before the policy moves**, or is clearly outside the arm (the camera feed
drops, USB disconnects). ZP writes the reason in `notes`.

Anything that happens while the policy is in control is scored, not redone. A trial is
**never** redone because the policy failed, hesitated or did something unexpected.

## Safety stops

**What counts.** ZP stops a trial when continuing could damage the arm, the scene or a person:
the arm is about to hit the table, the bowl, the camera mount or itself; it is leaving the
workspace; a cable is being pulled; or a servo stalls, overheats or reports an error.

**Who calls it.** Only ZP, who is at the arm (hardware rule). ZP writes
`safety_stop: <reason>` in `notes`.

**How to stop.** → and Esc both send the arm back to its start pose (see "Running a block"),
along a path that may be blocked.

- For a collision, a caught cable or a stalled servo: **cut power first**, then free things.
- Use → only when the path back home is clear.
- Don't use Esc to stop a trial in the middle of a hazard.

**How it is scored.** A safety stop caused by the policy is a real trial, scored from what the
video shows up to the stop. It is not redone.

| What the video shows before the stop | `outcome` | `failure_mode` |
|---|---|---|
| The cube was never grasped and lifted | `fail` | The first failure seen; if none is visible yet, `other` |
| The cube was grasped and lifted | `partial` | The first failure seen; if none is visible yet, `other` |

With `other`, `notes` keeps ZP's stop reason. Only a fault before the policy moves, or one
clearly outside the arm, falls under the redo rule instead.

## How big a difference is real?

With 20 trials per condition, chance alone moves the success count by a lot. A two-sided
Fisher exact test (`evaltool.py report` prints it, D6) needs roughly these gaps to reach p < 0.05:

| Better condition | Worse condition must be at or below |
|---|---|
| 20/20 | 15/20 |
| 18/20 | 11/20 |
| 16/20 | 9/20 |
| 14/20 | 6/20 |
| 12/20 | 4/20 |

So 14/20 vs 9/20 looks like a big difference but gives p ≈ 0.20. Report it as "a trend", not
as a proven result, or run more trials. Saying this out loud in an interview is a strength,
not a weakness.

## Report

```bash
python eval/evaltool.py report results/trials.csv --out results/RESULTS.md
python eval/evaltool.py demos results/recording_log.csv
```

`RESULTS.md` holds the summary table with Wilson 95% intervals, success by spot, failure-mode
counts and pairwise comparisons. Copy the summary table into the README.
