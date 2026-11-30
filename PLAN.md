# Plan: weeks 3–6

Commit at least 3 times a week, so the history shows the work over time.

## Week 3: build and calibrate ([setup.md](docs/setup.md))
- [ ] Label both power supplies and arm jacks with their voltage
- [ ] Assemble both arms, with a photo at each stage in `media/build/`
- [x] Install LeRobot v0.7.0 + Feetech SDK in the `lerobot` conda env; record the version in NOTES.md
- [ ] Find the ports; set motor IDs on the follower, then the leader
- [ ] Calibrate both arms (`zeel_follower`, `zeel_leader`); copy the files to `calibration/`
- [ ] Find the camera indices; fill in `scripts/config.sh`
- [ ] Teleoperate until you can do 10 clean picks in a row; log any jitter in NOTES.md

## Week 4: scene and data ([SOP.md](docs/SOP.md))
- [ ] Tape down the base, cameras and bowl outline; mark spots S1–S5; photograph the scene
- [ ] Fill in every `__` in the SOP
- [ ] Record 50 clean episodes (10 per spot), logging each attempt in `recording_log.csv`
- [ ] Record 50 sloppy episodes, with each one's flaws tagged
- [ ] Run `evaltool.py demos` and check spot coverage
- [ ] Replay a few episodes in the dataset visualizer; check that cameras and joints line up
- [ ] Confirm both datasets are on the Hub

## Week 5: train and evaluate ([eval_protocol.md](docs/eval_protocol.md))
- [ ] Train `act_clean50` with Trackio logging (set `TRACKIO_SPACE` for a public link); save `train_config.json` to `configs/`
- [ ] Train `act_sloppy50` with the same settings (needed in week 6, and it can train meanwhile)
- [ ] Schedule the `quality` experiment; run 20 trials of `act_clean50`, saving every video
- [ ] Push the model with a model card ([template](docs/model_card.md)) that states the success rate

## Week 6: experiments and write-up
- [ ] Finish the `quality` experiment: clean50 vs. sloppy50, interleaved
- [ ] Second experiment (pick one): `data_scale`, `generalization` or `policy`
- [ ] Run `evaltool.py report`; write [failure_analysis.md](docs/failure_analysis.md)
- [ ] Optional: fix the most common failure in the SOP, re-record, retrain and re-evaluate (this gives the third resume bullet)
- [ ] README: GIF, results table, "What failed and how I fixed it"
- [ ] Video (60–90 s): teleoperation → the robot running on its own → one failure and its cause
- [ ] Fill every X in the resume bullets with real numbers
