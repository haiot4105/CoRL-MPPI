# Car-like tuning progress

Updated: 2026-12-23 01:46:43 MSK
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

- Finished trials: 374 / 1050
- Complete: 22
- Pruned: 352
- Failed: 0
- Trials created: 438
- Trials reporting steps: 128
- Mean step: 26.59 / 35
- Step range: 8 to 35
- Best completed value: 342864

## mppi_rl

- Finished trials: 405 / 1050
- Complete: 23
- Pruned: 382
- Failed: 0
- Trials created: 469
- Trials reporting steps: 128
- Mean step: 24.62 / 35
- Step range: 7 to 35
- Best completed value: 114292

## Console

```
[mppi_rl] tuning: 40/750 trials finished; best=114292.27350491977
[mppi_rl] tuning: 50/750 trials finished; best=114292.27350491977
[mppi] tuning: 30/750 trials finished; best=342863.5281859715
[mppi_rl] tuning: 60/750 trials finished; best=114292.27350491977
[mppi] tuning: 40/750 trials finished; best=342863.5281859715
[mppi_rl] tuning: 70/750 trials finished; best=114292.27350491977
[mppi] tuning: 50/750 trials finished; best=342863.5281859715
[mppi_rl] tuning: 80/750 trials finished; best=114292.27350491977
[mppi_rl] tuning: 90/750 trials finished; best=114292.27350491977
[mppi] tuning: 60/750 trials finished; best=342863.5281859715
[mppi] tuning: 70/750 trials finished; best=342863.5281859715
[mppi_rl] tuning: 100/750 trials finished; best=114292.27350491977
```
