# Failure analysis

This file has two parts:

- **Scoring guide:** how to score a trial from its video. Fixed before the first trial
  (SP-2, #4); the outcome rubric itself is in [eval_protocol.md](eval_protocol.md) (D5).
- **Results:** filled in after week 6. The counts come from `python eval/evaltool.py report`.

## Scoring guide

### Failure modes

Every `partial` or `fail` trial gets exactly **one** mode. `success` trials get none.
These six modes are the same list as `KNOWN_MODES` in the code; `report` warns about any other
mode. Adding or renaming one means changing `KNOWN_MODES` in the same PR, and then rescoring
every trial already scored.

| Mode | Definition | Likely cause in the demos |
|---|---|---|
| `missed_grasp` | The gripper closes but doesn't hold the cube, or knocks it away. | Grasp height or wrist angle varies between demos. Too few demos at that spot. |
| `dropped_cube` | The cube is lifted, then falls before it is over the bowl. | Weak or off-centre grasps in the demos. The gripper opens early. |
| `hesitation` | The arm stalls or wobbles for 2.0 s or more (see the rule below), or the trial reaches the time limit with no other mode seen. | Pauses or re-grasps in the demos. Demos that disagree about which way to go. |
| `wrong_spot` | The arm reaches where the cube isn't, or releases the cube outside the bowl. | Spots covered unevenly. The policy learned an average path instead of looking at the cube. |
| `no_return_home` | The cube is in the bowl, but the arm doesn't go home. | Demos end before the arm is fully home, or the hold at home is too short. |
| `other` | Anything else, including a safety stop with no mode seen before it, and a cube pushed into the bowl without a lift (`push_in` in `notes`). Describe it in `notes`. | |

### Picking the one mode: the first unrecovered failure

1. Watch the whole trial once without stopping. Decide the outcome first, from the rubric.
2. If it is `partial` or `fail`, find **the first event that matches a mode and that the
   policy did not recover from**. That is the mode.
3. **Recovered** means the arm went on to finish the step it was on:

   | Step | Finished when |
   |---|---|
   | Reach and grasp | The cube is lifted off the table |
   | Carry | The cube is over the bowl |
   | Release | The cube rests in the bowl |
   | Return | The arm is at rest in the home pose |

   For example: a missed grasp, then a re-grasp that lifts the cube, is recovered. If the cube
   is then dropped, the mode is `dropped_cube`.
4. Write every recovered event in `notes` (for example `recovered: missed_grasp at 3.2 s`). The
   failure analysis uses them; the mode does not.
5. If two modes start at the same moment, take the one higher in this list:
   `missed_grasp`, `dropped_cube`, `wrong_spot`, `hesitation`, `other`.
   A concrete event (the cube slipping, the gripper closing on air) beats a stall that
   happens alongside it. `no_return_home` is never tied: it only applies when the cube ended
   in the bowl and no earlier mode was unrecovered.
6. Still unsure after a second look: take the earliest event, and write `unsure: <why>` in `notes`.

### `hesitation`, exactly

A stall is a stretch where the arm and gripper **make no progress on the current step**:
either no visible motion, or motion that goes back and forth without getting closer to the
step's goal (the cube, the bowl, or home).

- **Start:** the first frame of the stall. **End:** the first frame of clear motion towards the goal.
- It counts as `hesitation` if it lasts **2.0 s or more**, read from the video player's timestamps.
- Shorter stalls are not a failure. Note any of 1.0 s or more in `notes` (`pause 1.4 s at 5.0 s`).
- A trial that reaches the time limit with no other mode seen first is `hesitation`.

The 2.0 s threshold is a scoring rule, not a measurement. The pilot below checks whether two
scorers can apply it; it does not change during an experiment.

### Timing `duration_s`

An eval episode runs until the time limit or until ZP presses →, so the episode length is
**not** the task time. Time it from the video instead:

- **Start (t = 0):** the first frame of the episode.
- **End, `success`:** the first frame where the cube rests in the bowl and the arm is at rest
  in the home pose (the same pose as in the first frame). The first frame is home because every
  trial starts there, and `lerobot-rollout` moves the arm back to that start pose before each trial.
- **End, `partial` or `fail`:** the first frame of the mode's event (the frame the cube
  starts to fall, the gripper closes on air, the stall starts, and so on). For a timeout with
  no other mode, the end of the episode.
- Read the time from the video timestamp at 30 fps and write it to one decimal place, in seconds.

`report` uses `duration_s` of successful trials for the median time; the times of partial and
fail trials show when in the task the failures happen.

### Order of work for each trial

1. Open the episode (`video_ref`) and watch it once at normal speed. Use both camera views.
2. Decide `outcome` from the rubric.
3. For `partial` or `fail`: step through frames to find the first unrecovered failure; note its
   time and mode.
4. Find the end frame and write `duration_s`.
5. Add `notes`: recovered events, pauses of 1.0 s or more, `unsure:` reasons. Keep ZP's notes;
   add yours after them, separated by `; `.

### Pilot on public demos

Before the real trials, the procedure above is tried on 10 episodes of the public dataset
[`lerobot/svla_so101_pickplace`](https://huggingface.co/datasets/lerobot/svla_so101_pickplace)
(50 human teleoperated demos, 30 fps, cameras `up` and `side`).
Its task is "pink lego brick into the transparent box", so in this pilot the brick stands in
for the cube and the box for the bowl.

These are human demos, so nearly every episode should be a success. The pilot tests whether
the procedure is clear (timing, the first-failure rule, the stall rule), not the mode list.

**Episodes:** 1, 4, 5, 6, 9, 15, 19, 25, 30, 46. Picked with
`random.Random(4).sample(range(50), 10)`, sorted. View them in the LeRobot dataset visualizer, for example
<https://huggingface.co/spaces/lerobot/visualize_dataset?path=%2Flerobot%2Fsvla_so101_pickplace%2Fepisode_1>.

MM gets the episode numbers only, scores the same 10 without seeing these scores, and the two
are compared afterwards. This is a dry run of the D8 rescore.

| Episode | Outcome | Failure mode | `duration_s` | Notes |
|---|---|---|---|---|
| 1 | TODO(measure) | | | |
| 4 | TODO(measure) | | | |
| 5 | TODO(measure) | | | |
| 6 | TODO(measure) | | | |
| 9 | TODO(measure) | | | |
| 15 | TODO(measure) | | | |
| 19 | TODO(measure) | | | |
| 25 | TODO(measure) | | | |
| 30 | TODO(measure) | | | |
| 46 | TODO(measure) | | | |

**What was hard to score:** TODO(measure), after the pilot. Note anything where the rules
above left room for two answers, and the rule change it led to.

**Agreement with MM's blind scores:** TODO(measure), after MM scores the same episodes.

## Results

<!-- Paste the failure-mode table from results/RESULTS.md here. -->

| Experiment | Condition | missed_grasp | dropped_cube | hesitation | wrong_spot | no_return_home | other | Total |
|---|---|---|---|---|---|---|---|---|
| quality | clean50 | | | | | | | |
| quality | sloppy50 | | | | | | | |
| generalization | normal | | | | | | | |
| generalization | lighting | | | | | | | |
| generalization | bowl_moved | | | | | | | |

## Linking failures to the demos

For each of the two or three most common modes, answer:

1. **What happens.** One sentence, plus a link to one trial video and its GIF in `media/gifs/`.
2. **Where it happens.** Is it concentrated at one spot? Check the success-by-spot table.
3. **When it happens.** The spread of `duration_s` for that mode, and the recovered events in `notes`.
4. **What in the demos explains it.** Compare `results/recording_log.csv`: re-record reasons,
   the `flaws` tags in the sloppy set, and how long episodes took at that spot.

The fix-and-rerun loop is out of scope for P1 (D9), so no "after the fix" numbers are reported.

### Mode 1: __

### Mode 2: __

## What failed (README summary)

One short paragraph for the README: the most common failure, where and when it happens, and
its likely cause in the demos.
