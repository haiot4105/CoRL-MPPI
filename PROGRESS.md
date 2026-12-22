# Car-like tuning progress

Updated: 2026-12-22 18:32:59 MSK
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

- Finished trials: 86 / 300
- Complete: 9
- Pruned: 77
- Failed: 0
- Trials created: 150
- Trials reporting steps: 64
- Mean step: 30.98 / 35
- Step range: 27 to 35
- Best completed value: 571434

## mppi_rl

- Finished trials: 29 / 300
- Complete: 15
- Pruned: 14
- Failed: 0
- Trials created: 93
- Trials reporting steps: 64
- Mean step: 31.52 / 35
- Step range: 25 to 35
- Best completed value: 600005

## Console

```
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
[mppi_rl] tuning: 20/300 trials finished; best=1314291.1568567643
[mppi] tuning: 80/300 trials finished; best=571434.156349915
```
