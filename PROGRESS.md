# Car-like tuning progress

Updated: 2026-12-23 04:17:14 MSK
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

- Finished trials: 651 / 1050
- Complete: 25
- Pruned: 626
- Failed: 0
- Trials created: 715
- Trials reporting steps: 128
- Mean step: 29.94 / 35
- Step range: 19 to 35
- Best completed value: 228578

## mppi_rl

- Finished trials: 880 / 1050
- Complete: 27
- Pruned: 853
- Failed: 0
- Trials created: 944
- Trials reporting steps: 128
- Mean step: 28.79 / 35
- Step range: 12 to 35
- Best completed value: 7.46747

## Console

```
[mppi] tuning: 320/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 510/750 trials finished; best=7.4674715161980885
[mppi] tuning: 330/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 520/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 530/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 540/750 trials finished; best=7.4674715161980885
[mppi] tuning: 340/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 550/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 560/750 trials finished; best=7.4674715161980885
[mppi] tuning: 350/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 570/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 580/750 trials finished; best=7.4674715161980885
```
