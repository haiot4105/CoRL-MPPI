# Tuning progress

Updated: 2026-12-27 04:30:37 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 2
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

- Finished trials: 724
- Complete: 10
- Pruned: 714
- Failed: 0
- Trials created: 724
- Trials reporting steps: 128
- Mean step: 33.04 / 45
- Step range: 15 to 45
- Best completed value: 22232.5

### car-like mppi_rl

- Finished trials: 639
- Complete: 26
- Pruned: 613
- Failed: 0
- Trials created: 657
- Trials reporting steps: 128
- Mean step: 37.84 / 45
- Step range: 15 to 45
- Best completed value: 6.29526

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

- Finished trials: 248
- Complete: 7
- Pruned: 241
- Failed: 0
- Trials created: 248
- Trials reporting steps: 32
- Mean step: 43.28 / 45
- Step range: 36 to 45
- Best completed value: 3.30219

### diff-drive mppi_n_step

- Finished trials: 213
- Complete: 12
- Pruned: 201
- Failed: 0
- Trials created: 277
- Trials reporting steps: 64
- Mean step: 31.83 / 45
- Step range: 11 to 45
- Best completed value: 44450.5

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `latest.tgz`

### Diff-drive

- none yet

## Car-like console

```
[mppi] best trial #637: value=22232.539266258107; params={'ma_min_dist_weight': 509.22922090458724, 'ma_av_dist_weight': 42.43600207703948, 'ma_collision_weight': 1745.1033847622843, 'goal_weight': 21.615353295147234, 'decreased_goal_multiplier': 0.0001, 'terminal_weight': 617.6916827239438, 'jiggle_weight': 76.71631776162822, 'velocity_weight': 404.6303006242011}
[mppi] tuning finished
[mppi] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-26-18-23-08/mppi_config.xml
[mppi] scenario 1/3: circle-car-like-scenario-unc started
[mppi] scenario 1/3: circle-car-like-scenario-unc finished
[mppi] scenario 2/3: circle-layered-car-like-scenario-unc started
[mppi_rl] tuning: 210/100000 trials finished; best=6.295255810339798
[mppi_rl] tuning: 220/100000 trials finished; best=6.295255810339798
```

## Diff-drive console

```
[mppi_n_step] tuning: 140/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 150/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 160/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 170/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 180/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 190/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 200/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 210/100000 trials finished; best=44450.509224452486
```
