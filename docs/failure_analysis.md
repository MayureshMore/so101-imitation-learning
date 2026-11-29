# Failure analysis

Fill this in after week 6. The counts come from `python eval/evaltool.py report`.

## Failure modes

Give each failed or partial trial **one** main mode: the first thing that went wrong.
If you can't decide, use the earliest event in the video.

| Mode | Definition | Likely cause in the demos |
|---|---|---|
| `missed_grasp` | The gripper closes but doesn't hold the cube, or knocks it away. | Grasp height or wrist angle varies between demos. Too few demos at that spot. |
| `dropped_cube` | The cube is lifted, then falls before it is over the bowl. | Weak or off-centre grasps in the demos. The gripper opens early. |
| `hesitation` | The arm stalls or wobbles for more than about 2 s, or times out. | Pauses or re-grasps in the demos. Demos that disagree about which way to go. |
| `wrong_spot` | The arm reaches where the cube isn't, or releases the cube outside the bowl. | Spots covered unevenly. The policy learned an average path instead of looking at the cube. |
| `no_return_home` | The cube is in the bowl, but the arm doesn't go home. | Demos end before the arm is fully home, or the hold at home is too short. |
| `other` | Anything else. Describe it in `notes`. | |

You can add a mode, but define it here first and then re-check the trials you already scored.

## Results

<!-- Paste the failure-mode table from results/RESULTS.md here. -->

| Condition | missed_grasp | dropped_cube | hesitation | wrong_spot | no_return_home | other | Total |
|---|---|---|---|---|---|---|---|
| clean50 | | | | | | | |
| sloppy50 | | | | | | | |

## Linking failures to the demos

For each of the two or three most common modes, answer:

1. **What happens.** One sentence, plus a link to one trial video.
2. **Where it happens.** Is it concentrated at one spot? Check the success-by-spot table.
3. **What in the demos explains it.** Compare `results/recording_log.csv`: re-record reasons, the `flaws` tags in the sloppy set, and how long episodes took at that spot.
4. **What you changed.** The SOP revision, re-recorded episodes or training change.
5. **What happened next.** The new success count, from the same protocol.

### Mode 1: __

### Mode 2: __

## What failed and how I fixed it (README summary)

One short paragraph for the README: the most common failure, its cause in the demos, the fix
and the before/after numbers.
