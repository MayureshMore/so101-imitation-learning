# Evaluation protocol (weeks 5–6)

Every number in the README comes from this protocol. Fix the rules **before** the first
trial, and don't change them partway through an experiment.

## Scoring rubric

Score each trial from its video, not from memory.

| Outcome | Rule |
|---|---|
| `success` | The cube is resting in the bowl **and** the arm returns to the home pose, before the time limit. |
| `partial` | The cube was grasped and lifted, but the task was not finished: it missed the bowl, or the cube went in but the arm never returned home. |
| `fail` | The cube was never grasped and lifted, or the arm froze or timed out before the grasp. |

The plan only defines `partial` as "grasped but missed the bowl". Putting *cube in bowl, no
return home* under `partial` is a judgement call. Keep it or change it, but decide before
you run any trials.

Every `partial` or `fail` trial gets one main **failure mode**. See
[failure_analysis.md](failure_analysis.md) for the definitions.

## Trial setup

- **20 trials per condition**, 4 at each cube spot S1–S5.
- **Randomise the run order.** If you run S1 ×4, then S2 ×4 and so on, spot effects get mixed up with time-of-day effects (lighting, servo heat).
- **Interleave the conditions you compare.** Run clean and sloppy in alternating blocks within the same session, so lighting drift affects both equally.
- Use the same time limit for every trial: `EVAL_EPISODE_TIME_S` in `scripts/config.sh`.
- Use the same scene, lighting and cube as the recording SOP, unless the experiment changes them on purpose.
- Before every trial: arm at home, cube centred on its spot, bowl inside its outline.
- **Do not touch the robot during a trial.** If you must stop it for safety, score the trial `fail` and note why.

Generate a balanced, randomised schedule. It appends rows to `results/trials.csv` with the
outcome left blank, ready for you to fill in:

```bash
python eval/evaltool.py schedule --experiment quality --conditions clean50 sloppy50 \
    --trials 20 --spots 5 --seed 1 --append results/trials.csv
```

Then run each block with `scripts/eval.sh` (see the README). After each trial, fill in
`outcome`, `failure_mode`, `duration_s` and `video_ref`. For `video_ref`, use the eval dataset
episode index, for example `eval_act_clean50#7`.

## Experiments (run at least two)

| Experiment id | Conditions | Question |
|---|---|---|
| `quality` | `clean50`, `sloppy50` | How much does demo quality change success? **(headline)** |
| `data_scale` | `clean10`, `clean25`, `clean50` | How many demos does the task need? |
| `generalization` | `normal`, `lighting`, `bowl_moved` | How well does the policy handle changes it never saw? |
| `policy` | `act`, `diffusion` or `smolvla` | Which policy works best with a small dataset? |

For `data_scale`, train on the first N episodes of the clean dataset. Check that those
episodes still cover every spot evenly (the SOP's spot rotation takes care of this).

## How big a difference is real?

With 20 trials per condition, chance alone moves the success count by a lot. A two-sided
Fisher exact test (`evaltool.py report` prints it) needs roughly these gaps to reach p < 0.05:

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

`RESULTS.md` holds the summary table, success by spot, failure-mode counts and pairwise
comparisons. Copy the summary table into the README.
