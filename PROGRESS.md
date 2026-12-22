# Car-like tuning progress

Updated: 2026-12-23 02:01:46 MSK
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

- Finished trials: 410 / 1050
- Complete: 24
- Pruned: 386
- Failed: 0
- Trials created: 474
- Trials reporting steps: 128
- Mean step: 28.30 / 35
- Step range: 8 to 35
- Best completed value: 257150

## mppi_rl

- Finished trials: 428 / 1050
- Complete: 23
- Pruned: 405
- Failed: 0
- Trials created: 492
- Trials reporting steps: 128
- Mean step: 25.88 / 35
- Step range: 7 to 35
- Best completed value: 114292

## Console

```
[mppi] tuning: 50/750 trials finished; best=342863.5281859715
[mppi_rl] tuning: 80/750 trials finished; best=114292.27350491977
[mppi_rl] tuning: 90/750 trials finished; best=114292.27350491977
[mppi] tuning: 60/750 trials finished; best=342863.5281859715
[mppi] tuning: 70/750 trials finished; best=342863.5281859715
[mppi_rl] tuning: 100/750 trials finished; best=114292.27350491977
[mppi_rl] tuning: 110/750 trials finished; best=114292.27350491977
[mppi] tuning: 80/750 trials finished; best=342863.5281859715
[mppi_rl] tuning: 120/750 trials finished; best=114292.27350491977
[mppi] tuning: 90/750 trials finished; best=285720.62514179235
[mppi] tuning: 100/750 trials finished; best=285720.62514179235
[mppi] tuning: 110/750 trials finished; best=257149.71604238494
```
