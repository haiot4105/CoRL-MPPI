#!/usr/bin/env bash
set -euo pipefail

uv run sf_train.py \
  --experiment=corl_mppi_diffdrive_rl \
  --config_folder_path=configs/diffdrive \
  --train_for_env_steps=60000000 \
  --num_envs=128 \
  --with_wandb=False
