# Car-like tuning progress

Updated: 2026-12-22 19:03:06 MSK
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

- Finished trials: 119 / 300
- Complete: 9
- Pruned: 110
- Failed: 0
- Trials created: 183
- Trials reporting steps: 64
- Mean step: 30.98 / 35
- Step range: 27 to 35
- Best completed value: 571434

## mppi_rl

- Finished trials: 104 / 300
- Complete: 19
- Pruned: 85
- Failed: 0
- Trials created: 168
- Trials reporting steps: 64
- Mean step: 32.44 / 35
- Step range: 25 to 35
- Best completed value: 257149

## Console

```
[mppi] tuning: 80/300 trials finished; best=571434.156349915
[mppi_rl] tuning: 30/300 trials finished; best=600004.5035967758
[mppi] tuning: 90/300 trials finished; best=571434.156349915
[mppi_rl] tuning: 40/300 trials finished; best=285719.3236164572
[mppi_rl] tuning: 50/300 trials finished; best=257148.9691808539
[mppi_rl] tuning: 60/300 trials finished; best=257148.9691808539
[mppi_rl] tuning: 70/300 trials finished; best=257148.9691808539
[mppi_rl] tuning: 80/300 trials finished; best=257148.9691808539
[mppi] tuning: 100/300 trials finished; best=571434.156349915
[mppi_rl] tuning: 90/300 trials finished; best=257148.9691808539
[mppi] tuning: 110/300 trials finished; best=571434.156349915
[mppi_rl] tuning: 100/300 trials finished; best=257148.9691808539
```
