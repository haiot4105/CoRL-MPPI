# Car-like tuning progress

Updated: 2026-12-23 03:32:05 MSK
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

- Finished trials: 572 / 1050
- Complete: 25
- Pruned: 547
- Failed: 0
- Trials created: 636
- Trials reporting steps: 128
- Mean step: 29.55 / 35
- Step range: 16 to 35
- Best completed value: 228578

## mppi_rl

- Finished trials: 725 / 1050
- Complete: 26
- Pruned: 699
- Failed: 0
- Trials created: 789
- Trials reporting steps: 128
- Mean step: 27.86 / 35
- Step range: 11 to 35
- Best completed value: 7.46747

## Console

```
[mppi] tuning: 230/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 360/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 370/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 380/750 trials finished; best=7.4674715161980885
[mppi] tuning: 240/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 390/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 400/750 trials finished; best=7.4674715161980885
[mppi] tuning: 250/750 trials finished; best=228578.33999626656
[mppi] tuning: 260/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 410/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 420/750 trials finished; best=7.4674715161980885
[mppi] tuning: 270/750 trials finished; best=228578.33999626656
```
