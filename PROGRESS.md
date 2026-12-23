# Car-like tuning progress

Updated: 2026-12-23 07:17:49 MSK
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

- Finished trials: 1048 / 1050
- Complete: 25
- Pruned: 1023
- Failed: 0
- Trials created: 1050
- Trials reporting steps: 128
- Mean step: 30.67 / 35
- Step range: 20 to 35
- Best completed value: 228578

## mppi_rl

- Finished trials: 1050 / 1050
- Complete: 28
- Pruned: 1022
- Failed: 0
- Trials created: 1050
- Trials reporting steps: 128
- Mean step: 30.00 / 35
- Step range: 12 to 35
- Best completed value: 7.32382

## Console

```
[mppi] tuning: 630/750 trials finished; best=228578.33999626656
[mppi] tuning: 640/750 trials finished; best=228578.33999626656
[mppi] tuning: 650/750 trials finished; best=228578.33999626656
[mppi] tuning: 660/750 trials finished; best=228578.33999626656
[mppi] tuning: 670/750 trials finished; best=228578.33999626656
[mppi] tuning: 680/750 trials finished; best=228578.33999626656
[mppi] tuning: 690/750 trials finished; best=228578.33999626656
[mppi] tuning: 700/750 trials finished; best=228578.33999626656
[mppi] tuning: 710/750 trials finished; best=228578.33999626656
[mppi] tuning: 720/750 trials finished; best=228578.33999626656
[mppi] tuning: 730/750 trials finished; best=228578.33999626656
[mppi] tuning: 740/750 trials finished; best=228578.33999626656
```
