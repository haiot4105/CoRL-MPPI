# Car-like tuning progress

Updated: 2026-12-22 20:18:21 MSK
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

- Finished trials: 274 / 300
- Complete: 16
- Pruned: 258
- Failed: 0
- Trials created: 300
- Trials reporting steps: 64
- Mean step: 31.97 / 35
- Step range: 27 to 35
- Best completed value: 400005

## mppi_rl

- Finished trials: 241 / 300
- Complete: 19
- Pruned: 222
- Failed: 0
- Trials created: 300
- Trials reporting steps: 64
- Mean step: 32.52 / 35
- Step range: 25 to 35
- Best completed value: 257149

## Console

```
[mppi_rl] tuning: 190/300 trials finished; best=257148.9691808539
[mppi] tuning: 220/300 trials finished; best=400005.30367573496
[mppi] tuning: 230/300 trials finished; best=400005.30367573496
[mppi] tuning: 240/300 trials finished; best=400005.30367573496
[mppi_rl] tuning: 200/300 trials finished; best=257148.9691808539
[mppi_rl] tuning: 210/300 trials finished; best=257148.9691808539
[mppi] tuning: 250/300 trials finished; best=400005.30367573496
[mppi_rl] tuning: 220/300 trials finished; best=257148.9691808539
[mppi] tuning: 260/300 trials finished; best=400005.30367573496
[mppi_rl] tuning: 230/300 trials finished; best=257148.9691808539
[mppi] tuning: 270/300 trials finished; best=400005.30367573496
[mppi_rl] tuning: 240/300 trials finished; best=257148.9691808539
```
