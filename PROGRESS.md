# Car-like tuning progress

Updated: 2026-12-22 17:47:50 MSK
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

- Finished trials: 7 / 300
- Complete: 3
- Pruned: 4
- Failed: 0
- Trials created: 71
- Trials reporting steps: 64
- Mean step: 25.73 / 35
- Step range: 24 to 35
- Best completed value: 2.82858e+06

## mppi_rl

- Finished trials: 9 / 300
- Complete: 6
- Pruned: 3
- Failed: 0
- Trials created: 73
- Trials reporting steps: 64
- Mean step: 22.08 / 35
- Step range: 17 to 35
- Best completed value: 3.77143e+06

## Console

```
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-22-13-32-15
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-22-13-32-15
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-22-13-32-15
[mppi] tuning started
[mppi_rl] tuning started
```
