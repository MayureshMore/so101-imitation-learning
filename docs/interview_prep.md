# Interview prep

For each question: one sentence of answer, one number from your results, and one file or
video to point to. Fill these in from your own data once week 6 is done.

| # | Question | Evidence to cite |
|---|---|---|
| 1 | What makes a good demonstration? | SOP §4–5: one smooth path, a single grasp, the same approach every time, a clear end. Then the clean vs. sloppy result. |
| 2 | How did you keep 50 episodes consistent? | Taped scene, spot rotation, breaks every 10, re-record rules. `evaltool.py demos`: spot coverage, re-record count. |
| 3 | How many demos did the task need, and how do you know? | The `data_scale` experiment (10/25/50), with its confidence intervals. |
| 4 | What does action chunking in ACT do, and why does it help? | See the notes below. |
| 5 | What was your most common failure, and what caused it? | failure_analysis.md, mode 1: the count, the spot, the demo flaw it traces to. |
| 6 | Walk me through your recording SOP. | docs/SOP.md: scene → pre-checks → episode phases → re-record rules → log. |
| 7 | How would you spot a bad demo while you are still recording it? | SOP §8: gripper changes, flat joint plots, off-centre grasp in the wrist view, unusual length. |

## Notes on ACT (check the details in the ACT paper and your LeRobot config)

- **Action chunking:** the policy predicts the next *k* actions from one observation, not just
  one action. This cuts the number of decisions per episode by about a factor of *k*, so small
  errors have fewer chances to add up (compounding error). It also copes better with pauses
  in human demos, which confuse a policy that only predicts one step at a time.
- **CVAE:** ACT is trained as a conditional VAE, so it can represent demos that solve the task
  in slightly different ways without averaging them into a path that works for none of them.
  At test time the latent is set to its mean.
- **Temporal ensembling (optional):** run the policy every step and average the overlapping
  chunks, weighted towards older predictions, for smoother motion. Look up which setting your
  LeRobot version uses.
- **Link to your results:** if the sloppy policy hesitates more, that is the pause problem
  above showing through. Use it as a concrete story.

## Numbers to have ready

- Clean vs. sloppy success: X/20 vs. X/20, p = X
- Demos needed for about 80% success: X
- Most common failure mode: X (X of X failures)
- Re-records during clean recording: X of X attempts (main reason: X)
