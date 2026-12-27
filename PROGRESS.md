# Tuning progress

Updated: 2026-12-27 22:04:51 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 4
Diff-drive chunk: 2

## Settings

- Car-like: mppi and mppi_rl in parallel, n_jobs 64
- Diff-drive: mppi, mppi_rl, and mppi_n_step, one algorithm at a time
- Diff-drive n_jobs: 64, 32, and 64
- Both searches use 45 simulations per trial and 6-hour chunks
- Simulation threads: 4
- After each chunk: evaluate, zip results, push the archive to this branch

## Car-like

### car-like mppi

- Finished trials: 1904
- Complete: 17
- Pruned: 1887
- Failed: 0
- Trials created: 1904
- Trials reporting steps: 256
- Mean step: 30.55 / 45
- Step range: 11 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1094
- Complete: 46
- Pruned: 1048
- Failed: 0
- Trials created: 1094
- Trials reporting steps: 256
- Mean step: 40.30 / 45
- Step range: 15 to 45
- Best completed value: 5.91668

## Diff-drive

### diff-drive mppi

- Finished trials: 1116
- Complete: 14
- Pruned: 1102
- Failed: 0
- Trials created: 1116
- Trials reporting steps: 128
- Mean step: 40.87 / 45
- Step range: 23 to 45
- Best completed value: 5.04217

### diff-drive mppi_rl

- Finished trials: 457
- Complete: 30
- Pruned: 427
- Failed: 0
- Trials created: 489
- Trials reporting steps: 64
- Mean step: 43.86 / 45
- Step range: 36 to 45
- Best completed value: 3.13507

### diff-drive mppi_n_step

- Finished trials: 1248
- Complete: 15
- Pruned: 1233
- Failed: 0
- Trials created: 1248
- Trials reporting steps: 64
- Mean step: 37.14 / 45
- Step range: 18 to 45
- Best completed value: 5.90699

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `chunk-02-20261227-054328.tgz`
- `chunk-03-20261227-134451.tgz`
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `latest.tgz`

## Car-like console

```
[mppi_rl] best trial #906: value=5.916680669864517; params={'ma_min_dist_weight': 273.05940128255855, 'ma_av_dist_weight': 2.0130841179631065, 'ma_collision_weight': 447.27860849829165, 'goal_weight': 364.5678366737144, 'decreased_goal_multiplier': 0.001, 'terminal_weight': 279.4177074275423, 'jiggle_weight': 34.75996776522624, 'velocity_weight': 488.4513455491898}
[mppi_rl] tuning finished
[mppi_rl] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-27-10-44-57/mppi_rl_config.xml
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc started
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc finished
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc started
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc finished
[mppi_rl] scenario 3/3: corridor-diag-car-like-scenario-unc started
```

## Diff-drive console

```
[mppi_rl] tuning: 130/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 140/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 150/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 160/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 170/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 180/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 190/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 200/100000 trials finished; best=3.143279398063525
```
