# Car-like tuning progress

Updated: 2026-12-23 04:02:11 MSK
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

- Finished trials: 624 / 1050
- Complete: 25
- Pruned: 599
- Failed: 0
- Trials created: 688
- Trials reporting steps: 128
- Mean step: 29.84 / 35
- Step range: 19 to 35
- Best completed value: 228578

## mppi_rl

- Finished trials: 812 / 1050
- Complete: 26
- Pruned: 786
- Failed: 0
- Trials created: 876
- Trials reporting steps: 128
- Mean step: 28.43 / 35
- Step range: 11 to 35
- Best completed value: 7.46747

## Console

```
[mppi_rl] tuning: 440/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 450/750 trials finished; best=7.4674715161980885
[mppi] tuning: 290/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 460/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 470/750 trials finished; best=7.4674715161980885
[mppi] tuning: 300/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 480/750 trials finished; best=7.4674715161980885
[mppi] tuning: 310/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 490/750 trials finished; best=7.4674715161980885
[mppi_rl] tuning: 500/750 trials finished; best=7.4674715161980885
[mppi] tuning: 320/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 510/750 trials finished; best=7.4674715161980885
```
