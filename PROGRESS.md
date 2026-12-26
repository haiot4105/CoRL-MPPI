# Tuning progress

Updated: 2026-12-26 21:13:55 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 1
Diff-drive chunk: 1

## Settings

- Car-like: mppi and mppi_rl in parallel, n_jobs 64
- Diff-drive: mppi, mppi_rl, and mppi_n_step, one algorithm at a time
- Diff-drive n_jobs: 64, 32, and 64
- Both searches use 45 simulations per trial and 6-hour chunks
- Simulation threads: 4
- After each chunk: evaluate, zip results, push the archive to this branch

## Car-like

### car-like mppi

- Finished trials: 387
- Complete: 6
- Pruned: 381
- Failed: 0
- Trials created: 387
- Trials reporting steps: 64
- Mean step: 34.53 / 45
- Step range: 18 to 45
- Best completed value: 44454.3

### car-like mppi_rl

- Finished trials: 419
- Complete: 21
- Pruned: 398
- Failed: 0
- Trials created: 419
- Trials reporting steps: 64
- Mean step: 36.95 / 45
- Step range: 15 to 45
- Best completed value: 6.58485

## Diff-drive

### diff-drive mppi

- Finished trials: 531
- Complete: 8
- Pruned: 523
- Failed: 0
- Trials created: 531
- Trials reporting steps: 64
- Mean step: 38.77 / 45
- Step range: 23 to 45
- Best completed value: 5.04743

### diff-drive mppi_rl

- Finished trials: 105
- Complete: 3
- Pruned: 102
- Failed: 0
- Trials created: 137
- Trials reporting steps: 32
- Mean step: 32.84 / 45
- Step range: 18 to 45
- Best completed value: 3.32372

### diff-drive mppi_n_step

- Finished trials: 0
- Complete: 0
- Pruned: 0
- Failed: 0
- Trials created: 0
- Trials reporting steps: 0
- Mean step: 0.00 / 45
- Step range: None to None
- Best completed value: none yet

## Result archives

### Car-like

- none yet

### Diff-drive

- none yet

## Car-like console

```
[mppi_rl] best trial #275: value=6.584846354684287; params={'ma_min_dist_weight': 734.6294466875731, 'ma_av_dist_weight': 13.963112567372931, 'ma_collision_weight': 259.70622356497296, 'goal_weight': 121.1361941339247, 'decreased_goal_multiplier': 0.01, 'terminal_weight': 433.5733576789496, 'jiggle_weight': 1.6109763360075435, 'velocity_weight': 334.3138298158023}
[mppi_rl] tuning finished
[mppi_rl] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-26-09-42-06/mppi_rl_config.xml
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc started
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc finished
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc started
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc finished
[mppi_rl] scenario 3/3: corridor-diag-car-like-scenario-unc started
```

## Diff-drive console

```
[mppi_rl] tuning: 30/100000 trials finished; best=no completed trial
[mppi_rl] tuning: 40/100000 trials finished; best=no completed trial
[mppi_rl] tuning: 50/100000 trials finished; best=no completed trial
[mppi_rl] tuning: 60/100000 trials finished; best=no completed trial
[mppi_rl] tuning: 70/100000 trials finished; best=3.930348033725175
[mppi_rl] tuning: 80/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 90/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 100/100000 trials finished; best=3.3237214141122347
```
