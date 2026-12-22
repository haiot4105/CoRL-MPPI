# Car-like tuning progress

Updated: 2026-12-22 18:17:57 MSK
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

- Finished trials: 77 / 300
- Complete: 9
- Pruned: 68
- Failed: 0
- Trials created: 141
- Trials reporting steps: 64
- Mean step: 30.98 / 35
- Step range: 27 to 35
- Best completed value: 571434

## mppi_rl

- Finished trials: 19 / 300
- Complete: 12
- Pruned: 7
- Failed: 0
- Trials created: 83
- Trials reporting steps: 64
- Mean step: 28.92 / 35
- Step range: 23 to 35
- Best completed value: 1.31429e+06

## Console

```
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-22-13-32-15
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-22-13-32-15
[mppi] tuning started
[mppi_rl] tuning started
[mppi] tuning: 10/300 trials finished; best=2314291.4534897716
[mppi_rl] tuning: 10/300 trials finished; best=3028575.5895630047
[mppi] tuning: 20/300 trials finished; best=628577.151782183
[mppi] tuning: 30/300 trials finished; best=628577.151782183
[mppi] tuning: 40/300 trials finished; best=628577.151782183
[mppi] tuning: 50/300 trials finished; best=628577.151782183
[mppi] tuning: 60/300 trials finished; best=571434.156349915
[mppi] tuning: 70/300 trials finished; best=571434.156349915
```
