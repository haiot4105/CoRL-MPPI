# Car-like tuning progress

Updated: 2026-12-23 01:31:40 MSK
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

- Finished trials: 357 / 1050
- Complete: 22
- Pruned: 335
- Failed: 0
- Trials created: 421
- Trials reporting steps: 128
- Mean step: 24.75 / 35
- Step range: 7 to 35
- Best completed value: 342864

## mppi_rl

- Finished trials: 387 / 1050
- Complete: 23
- Pruned: 364
- Failed: 0
- Trials created: 451
- Trials reporting steps: 128
- Mean step: 23.02 / 35
- Step range: 4 to 35
- Best completed value: 114292

## Console

```
[mppi_rl] tuning: 20/750 trials finished; best=114292.27350491977
[mppi_rl] tuning: 30/750 trials finished; best=114292.27350491977
[mppi] tuning: 10/750 trials finished; best=342863.5281859715
[mppi] tuning: 20/750 trials finished; best=342863.5281859715
[mppi_rl] tuning: 40/750 trials finished; best=114292.27350491977
[mppi_rl] tuning: 50/750 trials finished; best=114292.27350491977
[mppi] tuning: 30/750 trials finished; best=342863.5281859715
[mppi_rl] tuning: 60/750 trials finished; best=114292.27350491977
[mppi] tuning: 40/750 trials finished; best=342863.5281859715
[mppi_rl] tuning: 70/750 trials finished; best=114292.27350491977
[mppi] tuning: 50/750 trials finished; best=342863.5281859715
[mppi_rl] tuning: 80/750 trials finished; best=114292.27350491977
```
