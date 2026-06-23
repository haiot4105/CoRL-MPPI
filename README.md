# CoRL-MPPI RL Training

This repository contains the reinforcement-learning training code used to obtain the proposal policies for CoRL-MPPI. The policies are trained with Independent PPO (IPPO) and parameter sharing in CAMAR environments, then exported to ONNX for downstream use.

## Repository Layout

- `sf_train.py`: Sample Factory training entry point.
- `sf_env.py`: CAMAR-to-Sample-Factory environment wrapper for the paper training setup.
- `sf_export.py`, `sf_export_onnx.py`: ONNX export entry point and exporter implementation.
- `configs/diffdrive/`: 32-agent differential-drive training scenarios.
- `configs/car_like/`: 32-agent car-like training scenarios.
- `scripts/`: reproducible training commands.
- `src/camar/`: CAMAR environment package used by the training code.

## Installation

The code targets Python 3.10.12 and CUDA-enabled JAX/Torch environments.

```bash
uv sync
```

Alternatively, install from `requirements.txt` in an existing environment:

```bash
pip install -r requirements.txt
pip install -e .
```

## Training

Differential-drive policy:

```bash
bash scripts/train_diffdrive.sh
```

Car-like policy:

```bash
bash scripts/train_car_like.sh
```

Both scripts use the paper training defaults:

- 32-agent circle scenarios and 32-agent random start-goal scenarios.
- `60,000,000` environment steps per policy.
- 128 parallel environments.
- `rollout=512`, `recurrence=64`, `batch_size=1024`, `num_epochs=1`.
- Reward weights: `on_goal=1.75`, `collision=4.6`, `pos_shaping=3.7`, `social=4.0`.
- Personal-space coefficient: `3.0`.
- Weights & Biases logging is disabled by default. Pass Sample Factory W&B flags explicitly if needed.

## ONNX Export

After training, export a checkpoint with:

```bash
uv run sf_export.py \
  --experiment=corl_mppi_diffdrive_rl \
  --config_folder_path=configs/diffdrive \
  --load_checkpoint_kind=latest
```

For the car-like policy, use `--experiment=corl_mppi_car_like_rl --config_folder_path=configs/car_like`.

The exporter writes `<train_dir>/<experiment>_<checkpoint_kind>.onnx`.

## Notes

This branch intentionally contains only the minimal RL training and export code for the paper setup. It excludes experiment-management YAMLs, private infrastructure settings, sweep definitions, unused graph-attention experiments, checkpoints, logs, and local training outputs.
