# Car-like tuning progress

Updated: 2026-12-23 05:17:26 MSK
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

- Finished trials: 778 / 1050
- Complete: 25
- Pruned: 753
- Failed: 0
- Trials created: 842
- Trials reporting steps: 128
- Mean step: 30.30 / 35
- Step range: 19 to 35
- Best completed value: 228578

## mppi_rl

- Finished trials: 1040 / 1050
- Complete: 27
- Pruned: 1013
- Failed: 0
- Trials created: 1050
- Trials reporting steps: 128
- Mean step: 29.85 / 35
- Step range: 12 to 35
- Best completed value: 7.46747

## Console

```
[mppi] tuning: 430/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 680/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 690/750 trials finished; best=7.4674715161980885
[mppi] tuning: 440/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 700/750 trials finished; best=7.4674715161980885
[mppi] tuning: 450/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 710/750 trials finished; best=7.4674715161980885
[mppi] tuning: 460/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 720/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 730/750 trials finished; best=7.4674715161980885
[mppi] tuning: 470/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 740/750 trials finished; best=7.4674715161980885
```
