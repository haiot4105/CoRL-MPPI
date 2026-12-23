# Car-like tuning progress

Updated: 2026-12-23 06:32:40 MSK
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

- Finished trials: 943 / 1050
- Complete: 25
- Pruned: 918
- Failed: 0
- Trials created: 1007
- Trials reporting steps: 128
- Mean step: 30.52 / 35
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
[mppi] tuning: 570/750 trials finished; best=228578.33999626656
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc finished
[mppi_rl] scenario 3/3: corridor-diag-car-like-scenario-unc started
[mppi] tuning: 580/750 trials finished; best=228578.33999626656
[mppi] tuning: 590/750 trials finished; best=228578.33999626656
[mppi] tuning: 600/750 trials finished; best=228578.33999626656
[mppi_rl] scenario 3/3: corridor-diag-car-like-scenario-unc finished
[mppi_rl] finished in 20809.9s; errors: 0
[mppi] tuning: 610/750 trials finished; best=228578.33999626656
[mppi] tuning: 620/750 trials finished; best=228578.33999626656
[mppi] tuning: 630/750 trials finished; best=228578.33999626656
[mppi] tuning: 640/750 trials finished; best=228578.33999626656
```
