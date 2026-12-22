# Car-like tuning progress

Updated: 2026-12-22 21:48:39 MSK
Status: finished, exit code 0
Host: selectel
Run: 2026-12-22_car-like-njobs64
Started: 2026-12-22 16:32 MSK

## Settings

- Algorithms: mppi and mppi_rl, in parallel
- Optuna trials: 300 per algorithm
- Optuna n_jobs: 64 per algorithm
- Simulation threads: 4
- Peak tuning threads: 512

## mppi

- Finished trials: 300 / 300
- Complete: 22
- Pruned: 278
- Failed: 0
- Trials created: 300
- Trials reporting steps: 64
- Mean step: 32.33 / 35
- Step range: 28 to 35
- Best completed value: 342864

## mppi_rl

- Finished trials: 300 / 300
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
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc started
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc finished
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc started
[mppi] scenario 2/3: circle-layered-car-like-scenario-unc finished
[mppi] scenario 3/3: corridor-diag-car-like-scenario-unc started
[mppi] scenario 3/3: corridor-diag-car-like-scenario-unc finished
[mppi] finished in 15964.8s; errors: 0
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc finished
[mppi_rl] scenario 3/3: corridor-diag-car-like-scenario-unc started
[mppi_rl] scenario 3/3: corridor-diag-car-like-scenario-unc finished
[mppi_rl] finished in 18263.6s; errors: 0
Pipeline finished in 18267.6s; errors: 0
```
