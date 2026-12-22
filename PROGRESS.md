# Car-like tuning progress

Updated: 2026-12-22 17:17:44 MSK
Status: running
Host: selectel
Run: 2026-12-22_car-like-njobs64
Started: 2026-12-22 16:32 MSK

## Settings

- Algorithms: mppi and mppi_rl, in parallel
- Optuna trials: 300 per algorithm
- Optuna n_jobs: 64 per algorithm
- Simulation threads: 4
- Peak tuning threads: 512

## mppi

- Finished trials: 0 / 300
- Complete: 0
- Pruned: 0
- Failed: 0
- Trials created: 64
- Trials reporting steps: 64
- Mean step: 15.88 / 35
- Step range: 14 to 30
- Best completed value: none yet

## mppi_rl

- Finished trials: 1 / 300
- Complete: 1
- Pruned: 0
- Failed: 0
- Trials created: 65
- Trials reporting steps: 64
- Mean step: 13.81 / 35
- Step range: 10 to 35
- Best completed value: 9.42857e+06

## Console

```
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-22-13-32-15
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-22-13-32-15
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-22-13-32-15
[mppi] tuning started
[mppi_rl] tuning started
```
