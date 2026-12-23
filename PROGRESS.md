# Car-like tuning progress

Updated: 2026-12-23 04:32:17 MSK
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

- Finished trials: 682 / 1050
- Complete: 25
- Pruned: 657
- Failed: 0
- Trials created: 746
- Trials reporting steps: 128
- Mean step: 30.07 / 35
- Step range: 19 to 35
- Best completed value: 228578

## mppi_rl

- Finished trials: 932 / 1050
- Complete: 27
- Pruned: 905
- Failed: 0
- Trials created: 996
- Trials reporting steps: 128
- Mean step: 29.00 / 35
- Step range: 12 to 35
- Best completed value: 7.46747

## Console

```
[mppi_rl] tuning: 560/750 trials finished; best=7.4674715161980885
[mppi] tuning: 350/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 570/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 580/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 590/750 trials finished; best=7.4674715161980885
[mppi] tuning: 360/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 600/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 610/750 trials finished; best=7.4674715161980885
[mppi] tuning: 370/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 620/750 trials finished; best=7.4674715161980885
[mppi] tuning: 380/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 630/750 trials finished; best=7.4674715161980885
```
