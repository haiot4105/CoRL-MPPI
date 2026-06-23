# CoRL-MPPI: Enhancing MPPI With Learnable Behaviours For Efficient And Provably-Safe Multi-Robot Collision Avoidance - Experiments

This directory contains the experiment suite for evaluating collision-avoidance controllers on multi-agent navigation tasks. It is intended to be used together with the source package in `../mppi-rl-src/mppi-rl`.

The experiments include predefined XML task sets, algorithm configurations, batch scripts, result files, plotting utilities, and notebooks for single-run visualization.

## Project Structure

```text
mppi-rl-experiments/
├── docker/
│   └── Dockerfile
├── docker-compose.yaml
├── generate/
│   ├── generate_*_scenarios.py
│   └── generated-tasks/
├── img/
├── processing/
│   ├── plot.ipynb
│   └── utils/
├── results/
│   └── final/
├── run/
│   ├── multiple_run.py
│   ├── single_run.ipynb
│   ├── tuning/
│   └── utils/
├── scripts/
│   ├── run_experiment.sh
│   ├── run_mppi_based_car_like.sh
│   └── run_mppi_based_small.sh
├── tasks/
│   ├── configs/
│   ├── car-like/
│   └── *-scenario-unc/
├── test/
└── visualization/
```

Important folders:

* `tasks/` stores XML scenarios and XML algorithm configurations.
* `run/` contains simulation entry points and shared experiment utilities.
* `scripts/` contains reproducibility scripts.
* `results/final/` stores the experiments result files.
* `processing/` contains utilities and Jupyter notebook for aggregating and plotting results.

## Installation in Docker

Docker is the recommended way to reproduce the experiments because the image builds the C++/Python source package and its native dependencies.

### Prerequisites

* Docker
* Docker Compose
* Git submodules initialized from the repository root:

```bash
git submodule update --init --recursive
```

### Repository Layout

The Docker setup expects the merged repository layout:

```text
<repo-root>/
├── .gitmodules
├── mppi-rl-src/
│   └── mppi-rl/
└── mppi-rl-experiments/
    ├── docker-compose.yaml
    ├── docker/
    ├── run/
    ├── scripts/
    └── tasks/
```

Run Docker commands from `mppi-rl-experiments/`:

```bash
cd mppi-rl-experiments
```

Create `.env` so bind-mounted files are owned by the current host user:

```bash
touch .env
echo USERNAME=$(whoami) >> .env
echo USER_UID=$(id -u) >> .env
echo USER_GID=$(id -g) >> .env
```

Build the development image:

```bash
docker compose build mppi-rl-dev
```

Start the container:

```bash
docker compose up -d mppi-rl-dev
```

Enter the container:

```bash
docker compose exec mppi-rl-dev zsh
```

Inside the container, the project is mounted at:

```bash
/home/${USERNAME}/mppi-rl-project
├── src
└── experiments
```

Use the experiment commands below from:

```bash
cd /home/${USERNAME}/mppi-rl-project/experiments
```

## Tasks

Task files are XML files named `<id>_task.xml`. Main task groups to reproduce paper:

| Task directory | Model | Number of tasks |
| :--- | :---: | :---: |
| `tasks/circle-scenario-unc` | differential-drive | 49 |
| `tasks/circle-layered-scenario-unc` | differential-drive | 12 |
| `tasks/corridor-diag-scenario-unc` | differential-drive | 20 |
| `tasks/car-like/circle-car-like-scenario-unc` | car-like | 49 |
| `tasks/car-like/circle-layered-car-like-scenario-unc` | car-like | 12 |
| `tasks/car-like/corridor-diag-car-like-scenario-unc` | car-like | 20 |

Additional task groups :

| Task directory | Model | Number of tasks |
| :--- | :---: | :---: |
| `tasks/circle-const-scenario-unc` | differential-drive | 91 |
| `tasks/corridor-scenario-unc` | differential-drive | 20 |
| `tasks/corridor-diag-layered-scenario-unc` | differential-drive | 8 |
| `tasks/mesh-dense-scenario-unc` | differential-drive | 40 |
| `tasks/random-scenario-unc` | differential-drive | 100 |
| `tasks/car-like/circle-const-car-like-scenario-unc` | car-like | 91 |
| `tasks/car-like/corridor-car-like-scenario-unc` | car-like | 20 |
| `tasks/car-like/corridor-diag-layered-car-like-scenario-unc` | car-like | 8 |
| `tasks/car-like/mesh-dense-car-like-scenario-unc` | car-like | 40 |
| `tasks/car-like/random-car-like-scenario-unc` | car-like | 100 |

## Supported Algorithms and Configurations

Algorithm configuration files are XML files named `<algorithm>_config.xml`. Configurations are stored under `tasks/configs/final/`. The main configurations are:

* `mppi_rl` – CoRL-MPPI algorithm
* `mppi_rl_small` – Low sampling version of CoRL-MPPI algorithm
* `mppi` – MPPI-ORCA algorithm
* `mppi_small` – Low sampling version of MPPI-ORCA algorithm
* `rl` - Standalone CoRL Policy
* `car_like_mppi_rl` – CoRL-MPPI algorithm for car-like kinematics
* `car_like_mppi` – MPPI-ORCA algorithm for car-like kinematics

## Running Experiments

### Single Run

Use `run/single_run.ipynb` for interactive debugging, visualization, and inspection of an individual task.

### Batch Runner

Use `run/multiple_run.py` to evaluate one algorithm over a range of XML tasks: 

```bash
python3 run/multiple_run.py \
  tasks/circle-scenario-unc \
  tasks/configs/final \
  results/ \
  5 5 50 10 \
  --alg mppi
```

Arguments:

```text
indir         directory with <id>_task.xml files
configdir     directory with <algorithm>_config.xml files
resultsdir    output directory
tasks_from    first task id
tasks_step    task id step
tasks_to      last task id
repeat_times  repetitions per selected task
--alg         algorithm/config prefix (e.g. `--alg mppi_rl`)
```

For scenario families where the number of agents is varied, pass:

```bash
python3 run/multiple_run.py \
  tasks/random-scenario-unc \
  tasks/configs/final \
  results/current \
  0 5 49 10 \
  --agents_from 10 \
  --agents_step 10 \
  --agents_to 50 \
  --alg mppi_rl
```

Results are written as whitespace-separated text tables with columns:

```text
number success collisions makespan flowtime delay time task_id seed
```

### Reproducing Predefined Runs

Run scripts from the `scripts/` directory:

```bash
cd scripts
```

Main experiments with MPPI-ORCA and CoRL-MPPI with differential-drive kinematics:

```bash
bash run_experiment.sh mppi final
bash run_experiment.sh mppi_rl final
```

Low sampling experiments with differential-drive kinematics:

```bash
bash run_mppi_based_small.sh final mppi_rl_small mppi_small
```

Car-like experiments:

```bash
bash run_mppi_based_car_like.sh final car_like_mppi_rl car_like_mppi
```

By default, the scripts write new files to `results/current/`. Create this directory before running the scripts if it does not exist:

```bash
mkdir -p ../results/current
```

## Results Processing

Final experiment results are stored in `results/final/`. The main analysis notebook is:

```text
processing/plot.ipynb
```

Reusable processing helpers are in `processing/utils/`:

* `preprocess_results.py` reads result tables and computes success, collision, makespan, flowtime, and travel-delay summaries.
* `plot_results.py` contains plotting utilities for metric-vs-agent-count figures.
* `travel_delay.py` contains delay helper computations.

The result reader resolves timestamped files such as:

```text
mppi_rl_result_circle_scenario_unc_17_05_2026_09_23_29.txt
```

and selects the latest matching file for a given algorithm and scenario when multiple timestamped files are present.
