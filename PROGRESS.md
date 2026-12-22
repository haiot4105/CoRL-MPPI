# Car-like tuning progress

Updated: 2026-12-23 02:16:49 MSK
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

- Finished trials: 444 / 1050
- Complete: 25
- Pruned: 419
- Failed: 0
- Trials created: 508
- Trials reporting steps: 128
- Mean step: 28.93 / 35
- Step range: 8 to 35
- Best completed value: 228578

## mppi_rl

- Finished trials: 451 / 1050
- Complete: 23
- Pruned: 428
- Failed: 0
- Trials created: 515
- Trials reporting steps: 128
- Mean step: 26.97 / 35
- Step range: 10 to 35
- Best completed value: 114292

## Console

```
[mppi_rl] tuning: 110/750 trials finished; best=114292.27350491977
[mppi] tuning: 80/750 trials finished; best=342863.5281859715
[mppi_rl] tuning: 120/750 trials finished; best=114292.27350491977
[mppi] tuning: 90/750 trials finished; best=285720.62514179235
[mppi] tuning: 100/750 trials finished; best=285720.62514179235
[mppi] tuning: 110/750 trials finished; best=257149.71604238494
[mppi_rl] tuning: 130/750 trials finished; best=114292.27350491977
[mppi] tuning: 120/750 trials finished; best=257149.71604238494
[mppi_rl] tuning: 140/750 trials finished; best=114292.27350491977
[mppi] tuning: 130/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 150/750 trials finished; best=114292.27350491977
[mppi] tuning: 140/750 trials finished; best=228578.33999626656
```
