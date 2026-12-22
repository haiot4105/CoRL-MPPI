# Car-like tuning progress

Updated: 2026-12-22 19:33:12 MSK
Status: running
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

- Finished trials: 157 / 300
- Complete: 9
- Pruned: 148
- Failed: 0
- Trials created: 221
- Trials reporting steps: 64
- Mean step: 31.42 / 35
- Step range: 27 to 35
- Best completed value: 571434

## mppi_rl

- Finished trials: 157 / 300
- Complete: 19
- Pruned: 138
- Failed: 0
- Trials created: 221
- Trials reporting steps: 64
- Mean step: 32.44 / 35
- Step range: 25 to 35
- Best completed value: 257149

## Console

```
[mppi_rl] tuning: 90/300 trials finished; best=257148.9691808539
[mppi] tuning: 110/300 trials finished; best=571434.156349915
[mppi_rl] tuning: 100/300 trials finished; best=257148.9691808539
[mppi] tuning: 120/300 trials finished; best=571434.156349915
[mppi_rl] tuning: 110/300 trials finished; best=257148.9691808539
[mppi_rl] tuning: 120/300 trials finished; best=257148.9691808539
[mppi] tuning: 130/300 trials finished; best=571434.156349915
[mppi_rl] tuning: 130/300 trials finished; best=257148.9691808539
[mppi] tuning: 140/300 trials finished; best=571434.156349915
[mppi_rl] tuning: 140/300 trials finished; best=257148.9691808539
[mppi] tuning: 150/300 trials finished; best=571434.156349915
[mppi_rl] tuning: 150/300 trials finished; best=257148.9691808539
```
