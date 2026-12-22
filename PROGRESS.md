# Car-like tuning progress

Updated: 2026-12-22 17:32:47 MSK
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

- Finished trials: 1 / 300
- Complete: 1
- Pruned: 0
- Failed: 0
- Trials created: 65
- Trials reporting steps: 64
- Mean step: 20.62 / 35
- Step range: 18 to 35
- Best completed value: 8.2e+06

## mppi_rl

- Finished trials: 2 / 300
- Complete: 2
- Pruned: 0
- Failed: 0
- Trials created: 66
- Trials reporting steps: 64
- Mean step: 18.38 / 35
- Step range: 13 to 35
- Best completed value: 8.34286e+06

## Console

```
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-22-13-32-15
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-22-13-32-15
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-22-13-32-15
[mppi] tuning started
[mppi_rl] tuning started
```
