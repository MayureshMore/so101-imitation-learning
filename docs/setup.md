# Week 3: build, install, calibrate, teleoperate

LeRobot renames flags between versions. Before you trust any command here, run it with
`--help` on your installed version, and record the version in [NOTES.md](../NOTES.md).

## 0. Power safety (do this first)

The leader and follower can use servos rated for different voltages. Seeed warns that
plugging a servo into the wrong supply burns it.

- [ ] Read the voltage on each arm's servos and on each power brick.
- [ ] Label each brick with tape: `LEADER — __ V` and `FOLLOWER — __ V`.
- [ ] Label each arm's power jack the same way.
- [ ] Never swap bricks while you debug. If something stops working, check this before anything else.

## 1. Assemble

Follow the official SO-101 assembly guide step by step. Take a photo at each stage and save
it as `media/build/NN_<stage>.jpg` for the README.

## 2. Install LeRobot

Install it from source, in its own folder, not inside this repo:

```bash
conda create -y -n lerobot python=3.10   # use the Python version the LeRobot README asks for
conda activate lerobot
conda install -y ffmpeg -c conda-forge
git clone https://github.com/huggingface/lerobot.git ~/lerobot
cd ~/lerobot && pip install -e ".[feetech]"
```

Log the exact version, because results depend on it:

```bash
pip show lerobot | head -2
git -C ~/lerobot rev-parse --short HEAD
```

Log in to Hugging Face with a **write** token and to Weights & Biases:

```bash
hf auth login        # older versions: huggingface-cli login
wandb login
```

## 3. Find the ports

Run this once per arm. Unplug the arm's USB cable when the script asks you to:

```bash
lerobot-find-port
```

On macOS, ports look like `/dev/tty.usbmodem5A7A0123451`. Put both ports in
[scripts/config.sh](../scripts/config.sh).

## 4. Set motor IDs (one arm at a time)

```bash
lerobot-setup-motors --robot.type=so101_follower --robot.port=$FOLLOWER_PORT
lerobot-setup-motors --teleop.type=so101_leader  --teleop.port=$LEADER_PORT
```

The script asks you to connect each motor on its own, in order from the gripper down.

## 5. Calibrate

Keep the same `id` for the whole project. Calibration files are stored under that name, and
every later command must use it.

```bash
lerobot-calibrate --robot.type=so101_follower --robot.port=$FOLLOWER_PORT --robot.id=$FOLLOWER_ID
lerobot-calibrate --teleop.type=so101_leader  --teleop.port=$LEADER_PORT  --teleop.id=$LEADER_ID
```

Copy the calibration JSON files into `calibration/` in this repo, so others can see the
setup you used. LeRobot keeps them under `~/.cache/huggingface/lerobot/calibration/`.

## 6. Find cameras

```bash
lerobot-find-cameras opencv
```

This saves a still image from each camera index. Check which index is the wrist camera and
which is the front camera, then set `WRIST_CAM` and `FRONT_CAM` in `scripts/config.sh`.
On macOS, camera indices can change when you replug a camera, so run this again whenever
you reconnect one.

## 7. Teleoperate

```bash
scripts/teleop.sh
```

Practise until the follower tracks you smoothly. You are ready to record when you can do the
task 10 times in a row without a re-grasp.

Log every problem in [NOTES.md](../NOTES.md): jitter, a joint that lags, a gripper that
does not close fully, calibration offsets.

## Troubleshooting

| Symptom | Check first |
|---|---|
| A motor is not found during setup | Is only that one motor connected? Is the arm powered? |
| The follower jerks or lags | Recalibrate both arms. Check that the USB cable is not loose. |
| One joint is offset from the leader | Recalibrate. During calibration, make sure the middle pose is really the middle of the range. |
| Keyboard controls do nothing during recording (macOS) | Give your terminal app Accessibility and Input Monitoring permission in System Settings → Privacy & Security. |
| Camera index points to the wrong camera | Run `lerobot-find-cameras opencv` again. Indices change when you replug. |
