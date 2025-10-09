# Enhancing MPPI With Learnable Behaviours For Efficent And Provably-Safe Multi-Robot Collision Avoidance

<p align="center">
  <img src="animations/mppi_rl3.svg" width="500"/>
</p>

---

### Overview

- **Scope**: This repository contains code for RL pretraining only. Code of MPPI with integrated RL policy will be released after publication. (The C++ implementation that integrates the RL policy into an MPPI controller is currently being refactored to support multiple hardware)

### Repository Structure

- `sf_main.py`: Entry point for training with Sample Factory.
- `sf_export.py` and `sf_export_onnx.py`: Export utilities (ONNX).
- `env_configs/`: Scenario configuration files used to define training environments.
- `src/camar/`: Fork of [`CAMAR`](https://github.com/AIRI-Institute/CAMAR.git) environment with additional scenarios and modified DiffDriveDynamic.
- `Dockerfile`: Containerized setup with CUDA base image.
- `requirements.txt`: Python dependencies.

### Training and Export

- Policies are trained on scenarios configured in `env_configs/`.
- Example end-to-end training and dual export to ONNX:

```bash
python3 sf_main.py --experiment=experiment_name && \
python3 sf_export.py --experiment=experiment_name --use_rnn=True --eval_deterministic=False --load_checkpoint_kind=latest
```

Notes:
- `sf_main.py` uses Sample Factory and registers the external `CAMAR` environment as a custom env for Sample Factory usage.
- Training statistics (e.g., SR/FT/MS/CO) are logged and can be monitored via TensorBoard/W&B if enabled.

### CAMAR environment

CAMAR is a separate environment project. In this repo, it is added and used by registering it as a custom environment for Sample Factory.

### Key Arguments

From `sf_main.py` (additional custom arguments):

- `--config_folder_path`: Path to scenario configs (default: `env_configs`).
- `--num_envs`: Number of parallel environments for training (default: `128`).
- `--env_seed`: Environment RNG seed (default: `0`).

Common Sample Factory arguments are also supported (see Sample Factory docs), and defaults are overridden in `sf_main.py` (e.g., `recurrence`, `rollout`, `ppo_epochs`, `batch_size`, async/serial settings, logging, W&B project name, checkpointing).

### Acknowledgements

This work builds upon Sample Factory and includes `CAMAR` environment.
