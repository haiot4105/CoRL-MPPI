# Tuning progress

Updated: 2026-12-27 03:00:16 MSK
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

- Finished trials: 642
- Complete: 7
- Pruned: 635
- Failed: 0
- Trials created: 706
- Trials reporting steps: 128
- Mean step: 30.98 / 45
- Step range: 15 to 45
- Best completed value: 44454.3

### car-like mppi_rl

- Finished trials: 585
- Complete: 25
- Pruned: 560
- Failed: 0
- Trials created: 649
- Trials reporting steps: 128
- Mean step: 36.29 / 45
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

- Finished trials: 2
- Complete: 0
- Pruned: 2
- Failed: 0
- Trials created: 66
- Trials reporting steps: 64
- Mean step: 10.56 / 45
- Step range: 7 to 26
- Best completed value: none yet

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `latest.tgz`

### Diff-drive

- none yet

## Car-like console

```
[mppi_rl] tuning: 140/100000 trials finished; best=6.295255810339798
[mppi] tuning: 210/100000 trials finished; best=44454.3440550314
[mppi] tuning: 220/100000 trials finished; best=44454.3440550314
[mppi_rl] tuning: 150/100000 trials finished; best=6.295255810339798
[mppi] tuning: 230/100000 trials finished; best=44454.3440550314
[mppi] tuning: 240/100000 trials finished; best=44454.3440550314
[mppi_rl] tuning: 160/100000 trials finished; best=6.295255810339798
[mppi] tuning: 250/100000 trials finished; best=44454.3440550314
```

## Diff-drive console

```
[mppi_rl] tuning: 240/100000 trials finished; best=3.3021867588386757
[mppi_rl] best trial #222: value=3.3021867588386757; params={'ma_min_dist_weight': 32.99950761308972, 'ma_av_dist_weight': 0.8712275582668989, 'ma_collision_weight': 111.2002327165857, 'goal_weight': 441.7905255122634, 'decreased_goal_multiplier': 0.01, 'terminal_weight': 562.4940959818156, 'jiggle_weight': 1.1716766862717087, 'velocity_weight': 376.9194666983716}
[mppi_rl] tuning finished
[mppi_rl] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-diff-drive-2026-12-26-10-00-10/mppi_rl_config.xml
[mppi_rl] scenario 1/3: circle-scenario-unc started
[mppi_n_step] tuning started
[mppi_rl] scenario 1/3: circle-scenario-unc finished
[mppi_rl] scenario 2/3: circle-layered-scenario-unc started
```
