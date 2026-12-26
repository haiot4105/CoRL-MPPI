# Car-like tuning progress

Updated: 2026-12-26 12:57:06 MSK
Status: running
Host: selectel
Run: 2026-12-26_car-like-search2
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Current chunk: 1

## Settings

- Algorithms: mppi and mppi_rl, in parallel
- Search: develop/common 8e02152 car-like space, 45 simulations per trial
- Duration: 60 hours, tuning chunks of 6 hours
- After each chunk: evaluate, zip results, push the archive to this branch
- Optuna n_jobs: 64 per algorithm
- Simulation threads: 4
- Peak tuning threads: 512

## mppi

- Finished trials: 0
- Complete: 0
- Pruned: 0
- Failed: 0
- Trials created: 64
- Trials reporting steps: 64
- Mean step: 3.14 / 45
- Step range: 2 to 7
- Best completed value: none yet

## mppi_rl

- Finished trials: 1
- Complete: 0
- Pruned: 1
- Failed: 0
- Trials created: 65
- Trials reporting steps: 64
- Mean step: 3.80 / 45
- Step range: 2 to 10
- Best completed value: none yet

## Result archives

- none yet

## Console

```
 Container mppi-rl-experiments-mppi-rl-dev-1 Running 
car_like_mppi_orca.yaml timeout 21600
car_like_mppi_rl.yaml timeout 21600
2026-12-26 12:42:06 starting chunk 1 timeout 21600s
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-26-09-42-06
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-26-09-42-06
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-26-09-42-06
[mppi_rl] tuning started
[mppi] tuning started
```
