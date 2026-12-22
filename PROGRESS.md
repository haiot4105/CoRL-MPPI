# Car-like tuning progress

Updated: 2026-12-23 00:31:28 MSK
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

- Finished trials: 300 / 1050
- Complete: 22
- Pruned: 278
- Failed: 0
- Trials created: 300
- Trials reporting steps: 64
- Mean step: 32.33 / 35
- Step range: 28 to 35
- Best completed value: 342864

## mppi_rl

- Finished trials: 300 / 1050
- Complete: 23
- Pruned: 277
- Failed: 0
- Trials created: 300
- Trials reporting steps: 64
- Mean step: 32.62 / 35
- Step range: 25 to 35
- Best completed value: 114292

## Console

```
(console log is empty)
```
