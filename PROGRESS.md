# Car-like tuning progress

Updated: 2026-12-23 01:01:34 MSK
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

- Finished trials: 331 / 1050
- Complete: 22
- Pruned: 309
- Failed: 0
- Trials created: 395
- Trials reporting steps: 128
- Mean step: 21.04 / 35
- Step range: 5 to 35
- Best completed value: 342864

## mppi_rl

- Finished trials: 354 / 1050
- Complete: 23
- Pruned: 331
- Failed: 0
- Trials created: 418
- Trials reporting steps: 128
- Mean step: 20.02 / 35
- Step range: 4 to 35
- Best completed value: 114292

## Console

```
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-22-21-31-29
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-22-21-31-29
[mppi] tuning started
[mppi_rl] tuning started
[mppi_rl] tuning: 10/750 trials finished; best=114292.27350491977
[mppi_rl] tuning: 20/750 trials finished; best=114292.27350491977
[mppi_rl] tuning: 30/750 trials finished; best=114292.27350491977
[mppi] tuning: 10/750 trials finished; best=342863.5281859715
[mppi] tuning: 20/750 trials finished; best=342863.5281859715
[mppi_rl] tuning: 40/750 trials finished; best=114292.27350491977
[mppi_rl] tuning: 50/750 trials finished; best=114292.27350491977
[mppi] tuning: 30/750 trials finished; best=342863.5281859715
```
