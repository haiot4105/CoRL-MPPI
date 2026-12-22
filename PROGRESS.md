# Car-like tuning progress

Updated: 2026-12-23 02:31:52 MSK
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

- Finished trials: 472 / 1050
- Complete: 25
- Pruned: 447
- Failed: 0
- Trials created: 536
- Trials reporting steps: 128
- Mean step: 29.16 / 35
- Step range: 12 to 35
- Best completed value: 228578

## mppi_rl

- Finished trials: 536 / 1050
- Complete: 26
- Pruned: 510
- Failed: 0
- Trials created: 600
- Trials reporting steps: 128
- Mean step: 27.35 / 35
- Step range: 11 to 35
- Best completed value: 7.46747

## Console

```
[mppi] tuning: 140/750 trials finished; best=228578.33999626656
[mppi] tuning: 150/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 160/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 170/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 180/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 190/750 trials finished; best=7.4674715161980885
[mppi] tuning: 160/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 200/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 210/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 220/750 trials finished; best=7.4674715161980885
[mppi] tuning: 170/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 230/750 trials finished; best=7.4674715161980885
```
