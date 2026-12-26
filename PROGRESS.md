# Tuning progress

Updated: 2026-12-26 19:28:32 MSK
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

- Finished trials: 389
- Complete: 16
- Pruned: 373
- Failed: 0
- Trials created: 419
- Trials reporting steps: 64
- Mean step: 34.30 / 45
- Step range: 15 to 45
- Best completed value: 7.09928

## Diff-drive

### diff-drive mppi

- Finished trials: 501
- Complete: 8
- Pruned: 493
- Failed: 0
- Trials created: 531
- Trials reporting steps: 64
- Mean step: 37.28 / 45
- Step range: 23 to 45
- Best completed value: 5.04743

### diff-drive mppi_rl

- Finished trials: 0
- Complete: 0
- Pruned: 0
- Failed: 0
- Trials created: 0
- Trials reporting steps: 0
- Mean step: 0.00 / 45
- Step range: None to None
- Best completed value: none yet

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
[mppi] tuning: 380/100000 trials finished; best=44454.3440550314
[mppi_rl] tuning: 380/100000 trials finished; best=7.104322311416346
[mppi] best trial #173: value=44454.3440550314; params={'ma_min_dist_weight': 594.2729659924887, 'ma_av_dist_weight': 62.37826315930962, 'ma_collision_weight': 8456.588446367909, 'goal_weight': 6.3873905965084825, 'decreased_goal_multiplier': 0.0001, 'terminal_weight': 561.5390601550498, 'jiggle_weight': 92.50181798542181, 'velocity_weight': 428.4713613973157}
[mppi] tuning finished
[mppi] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-26-09-42-06/mppi_config.xml
[mppi] scenario 1/3: circle-car-like-scenario-unc started
[mppi] scenario 1/3: circle-car-like-scenario-unc finished
[mppi] scenario 2/3: circle-layered-car-like-scenario-unc started
```

## Diff-drive console

```
[mppi] tuning: 430/100000 trials finished; best=5.047427530528181
[mppi] tuning: 440/100000 trials finished; best=5.047427530528181
[mppi] tuning: 450/100000 trials finished; best=5.047427530528181
[mppi] tuning: 460/100000 trials finished; best=5.047427530528181
[mppi] tuning: 470/100000 trials finished; best=5.047427530528181
[mppi] tuning: 480/100000 trials finished; best=5.047427530528181
[mppi] tuning: 490/100000 trials finished; best=5.047427530528181
[mppi] tuning: 500/100000 trials finished; best=5.047427530528181
```
