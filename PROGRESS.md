# Car-like tuning progress

Updated: 2026-12-22 18:02:53 MSK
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

- Finished trials: 14 / 300
- Complete: 7
- Pruned: 7
- Failed: 0
- Trials created: 78
- Trials reporting steps: 64
- Mean step: 30.00 / 35
- Step range: 27 to 35
- Best completed value: 1.57143e+06

## mppi_rl

- Finished trials: 11 / 300
- Complete: 8
- Pruned: 3
- Failed: 0
- Trials created: 75
- Trials reporting steps: 64
- Mean step: 25.80 / 35
- Step range: 19 to 35
- Best completed value: 3e+06

## Console

```
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-22-13-32-15
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-22-13-32-15
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-22-13-32-15
[mppi] tuning started
[mppi_rl] tuning started
[mppi] tuning: 10/300 trials finished; best=2314291.4534897716
[mppi_rl] tuning: 10/300 trials finished; best=3028575.5895630047
```
