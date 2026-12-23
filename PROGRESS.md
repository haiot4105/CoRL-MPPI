# Car-like tuning progress

Updated: 2026-12-23 06:17:38 MSK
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

- Finished trials: 902 / 1050
- Complete: 25
- Pruned: 877
- Failed: 0
- Trials created: 966
- Trials reporting steps: 128
- Mean step: 30.49 / 35
- Step range: 19 to 35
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
[mppi] tuning: 510/750 trials finished; best=228578.33999626656
[mppi] tuning: 520/750 trials finished; best=228578.33999626656
[mppi] tuning: 530/750 trials finished; best=228578.33999626656
[mppi] tuning: 540/750 trials finished; best=228578.33999626656
[mppi] tuning: 550/750 trials finished; best=228578.33999626656
[mppi] tuning: 560/750 trials finished; best=228578.33999626656
[mppi] tuning: 570/750 trials finished; best=228578.33999626656
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc finished
[mppi_rl] scenario 3/3: corridor-diag-car-like-scenario-unc started
[mppi] tuning: 580/750 trials finished; best=228578.33999626656
[mppi] tuning: 590/750 trials finished; best=228578.33999626656
[mppi] tuning: 600/750 trials finished; best=228578.33999626656
```
