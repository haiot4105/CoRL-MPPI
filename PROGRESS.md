# Car-like tuning progress

Updated: 2026-12-23 00:46:31 MSK
Status: running
Host: selectel
Run: 2026-12-23_car-like-continue-10h
Started: 2026-12-23 continuation of the 300-trial studies

## Settings

- Algorithms: mppi and mppi_rl, in parallel
- Previous trials kept: 300 per algorithm
- Additional Optuna trials: 750 per algorithm
- Target finished trials: 1050 per algorithm
- Optuna n_jobs: 64 per algorithm
- Simulation threads: 4
- Peak tuning threads: 512

## mppi

- Finished trials: 303 / 1050
- Complete: 22
- Pruned: 281
- Failed: 0
- Trials created: 367
- Trials reporting steps: 128
- Mean step: 18.52 / 35
- Step range: 4 to 35
- Best completed value: 342864

## mppi_rl

- Finished trials: 328 / 1050
- Complete: 23
- Pruned: 305
- Failed: 0
- Trials created: 392
- Trials reporting steps: 128
- Mean step: 18.25 / 35
- Step range: 3 to 35
- Best completed value: 114292

## Console

```
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-22-21-31-29
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-22-21-31-29
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-22-21-31-29
[mppi] tuning started
[mppi_rl] tuning started
[mppi_rl] tuning: 10/750 trials finished; best=114292.27350491977
[mppi_rl] tuning: 20/750 trials finished; best=114292.27350491977
```
