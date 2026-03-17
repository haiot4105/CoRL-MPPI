# Reinforcement Learning Guided Model Predictive Path Integral for Multi-Agent Collision Avoidance

## Description

> TODO

## Table of Content

> TODO

## Project Structure

> TODO

    .
    ├── docker
    │   └── Dockerfile
    ├── generate
    │   ├── generate_circle_scenarios.py
    │   ├── generate_mesh_scenarios.py
    │   ├── generate_random_empty_scenarios.py
    │   └── generate_random_empty_scenarios_heter.py
    ├── img
    ├── processing
    │   └── plot.ipynb
    ├── results
    ├── run
    │   ├── tuning
    │   │   ├── __init__.py
    │   │   ├── mppi_optuna.db
    │   │   ├── tuning.py
    │   │   └── tuning_lambda.py
    │   ├── utils
    │   │   ├── __init__.py
    │   │   ├── dyn_models.py
    │   │   ├── exp_results.py
    │   │   ├── experiment.py
    │   │   ├── get_controller.py
    │   │   ├── integrate.py
    │   │   ├── unc_exp_params.py
    │   │   └── visualize.py
    │   ├── __init__.py
    │   ├── multiple_run.py
    │   └── single_run.ipynb
    ├── scripts
    │   ├── run_mppi.sh
    │   ├── run_mppi_debug.sh
    │   ├── run_mppi_rl.sh
    │   └── run_mppi_rl_debug.sh
    ├── tasks
    │   ├── circle-scenario
    │   ├── circle-scenario-unc
    │   ├── configs
    │   ├── mesh-scenario
    │   │   ├── dense
    │   │   ├── middle
    │   │   ├── sparse
    │   │   └── super-dense
    │   ├── mesh-scenario-unc
    │   │   ├── dense
    │   │   ├── middle
    │   │   ├── sparse
    │   │   └── super-dense
    │   ├── random-scenario
    │   └── random-scenario-unc
    ├── test
    │   ├── __init__.py
    │   ├── img
    │   ├── tasks
    │   ├── examine_integrators.ipynb
    │   └── test_rl_eq.py   
    ├── visualization
    │   └──distribution_vis.ipynb
    ├── docker-compose.yaml
    └── README.md

## Requirements and Installation

### Install in Docker (Recommended)

Experiments are intended to be executed inside a Docker container. The project includes a multi-stage `Dockerfile` and a `docker-compose.yml` with three services:

* `base` — Ubuntu image, system dependencies, Python packages
* `mppi-rl-build` — additionally builds and installs OR-Tools, ONNX Runtime, MPPI implementations
* `mppi-rl-dev` — development container with source code and experiment folders mounted as volumes

#### Prerequisites

* Docker + Docker compose


#### Required repository layout

The Docker setup expects the CoRL-MPPI source code to be placed in a sibling directory next to the current folder:

    <parent>/
    ├── mppi-rl-experiments/        # current branch (contains docker/, run/, tasks/, scripts/, docker-compose.yml, ...)
    └── mppi-rl-src/                # code from the `develop/src` branch
                

To get the required repository layout, choose (or create) a parent directory where both folders will live, then clone the repositories as siblings:

1. Create a parent folder and enter it:

```bash
mkdir -p mppi-rl-workspace
cd mppi-rl-workspace
```

2. Сlone the same repo twice into sibling directories

```bash
git clone https://github.com/haiot4105/MPPI-RL-Collision-Avoidance mppi-rl-experiments
git clone https://github.com/haiot4105/MPPI-RL-Collision-Avoidance mppi-rl-src
```

3. Сheckout the required branch with the code

```bash
cd mppi-rl-src
git checkout develop/src
git submodule update --init --recursive
```

4. Сheckout the required branch with the experiments

```bash
cd mppi-rl-experiments
git checkout develop/experiments
```

#### Build image and run container

Setup `.env` file to use volume binding with correct permissions

```bash
touch .env
echo USERNAME=$(whoami) >> .env
echo USER_UID=$(id -u) >> .env
echo USER_GID=$(id -g) >> .env
```


Build the dev image:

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

Inside the container, your working directory is:

```bash
/home/${USERNAME}/mppi-rl-project
```

Your experiments are mounted under:

```bash
/home/${USERNAME}/mppi-rl-project/experiments
```

### Install without Docker

> TODO

## Launching Experiments

### Input

> TODO

#### Agents Configuarations

> TODO

### Available Tasks

> TODO

### Supported Algorithms

This project currently supports the following collision avoidance algorithms:

> TODO

The implementations of these algorithms are located in the `main` branch of this repository. Example configuration files for each algorithm can be found in the `tasks/config` folder.

#### Evaluate Own Collision Avoidance Algorithm

> TODO

### Launch

To conduct numerical experiments, use the provided Jupyter Notebook or Python script located in the `run/` subfolder:

1. `run/utils/` – Python scripts that implement experiment execution and simulation

2. `run/single_run.ipynb` – Jupyter Notebook to run a single experiment and obtain a vizaulisation.

3. `run/multiple_run.py` – Python script to perform an evaluation over a set of tasks. For detailed information about the available options and parameters, run:

```bash
python3 run/multiple_run.py -h
```

In short, the `multiple_run.py` script:

* runs tasks stored in a single directory (passed as an argument);
* expects task files to follow the naming pattern: `*id*_task.xml`;
* runs the algorithm specified via `--alg`;
* loads the algorithm configuration from afile `*alg*_config.xml` inside directory provided as an argument;
* writes results to the output directory provided as an argument;
* allows selecting a subset of tasks via: start task id, end task id, and step;
* supports multiple repetitions per task.

**Example:**

```bash
python3 run/multiple_run.py tasks/circle-scenario-unc tasks/configs results/current 10 10 50 5 --alg mppi
```

You can also run the same tasks with different agent counts using `--agents_from`, `--agents_step`, and `--agents_to`.

**Example:**

```bash
python3 run/multiple_run.py tasks/random-scenario-unc tasks/configs results/current 0 10 49 3 --agents_from 10 --agents_step 15 --agents_to 50 --alg mppi
```

### Reproducing experiments on predefined scenarios

To reproduce the main benchmark runs with `MPPI-ORCA` and `CoRL-MPPI` on the `Mesh (dense)`, `Circle`, and `Random` scenario families, use the provided bash script(s) from the `scripts/` directory. These scripts run the same scenario sets as in our paper and launch `run/multiple_run.py` with the corresponding parameters.

**Example:**

```bash
cd scripts
bash run_mppi.sh
bash run_mppi_rl.sh
```

## Results Processing

> TODO

## Citing This Work

> TODO

## Contact

For questions or further information, please contact:

* Stepan Dergachev (*<dergachev@isa.ru>* or *<sadergachev@hse.ru>*)

## References

> TODO
