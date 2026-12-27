# Tuning progress

Updated: 2026-12-27 16:18:22 MSK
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

- Finished trials: 1474
- Complete: 13
- Pruned: 1461
- Failed: 0
- Trials created: 1538
- Trials reporting steps: 256
- Mean step: 28.09 / 45
- Step range: 6 to 45
- Best completed value: 11.0495

### car-like mppi_rl

- Finished trials: 938
- Complete: 40
- Pruned: 898
- Failed: 0
- Trials created: 1002
- Trials reporting steps: 256
- Mean step: 36.42 / 45
- Step range: 8 to 45
- Best completed value: 5.93734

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

- Finished trials: 248
- Complete: 7
- Pruned: 241
- Failed: 0
- Trials created: 280
- Trials reporting steps: 64
- Mean step: 23.53 / 45
- Step range: 3 to 45
- Best completed value: 3.30219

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
[mppi] tuning: 240/100000 trials finished; best=11.04946805871535
[mppi] tuning: 250/100000 trials finished; best=11.04946805871535
[mppi_rl] tuning: 40/100000 trials finished; best=5.937336768497184
[mppi] tuning: 260/100000 trials finished; best=11.04946805871535
[mppi] tuning: 270/100000 trials finished; best=11.04946805871535
[mppi] tuning: 280/100000 trials finished; best=11.04946805871535
[mppi] tuning: 290/100000 trials finished; best=11.04946805871535
[mppi] tuning: 300/100000 trials finished; best=11.04946805871535
```

## Diff-drive console

```
[mppi] tuning: 580/100000 trials finished; best=5.042174951012285
[mppi] best trial #874: value=5.042174951012285; params={'ma_min_dist_weight': 45.614868360006305, 'ma_av_dist_weight': 887.7189392548984, 'ma_collision_weight': 3027.879962347754, 'goal_weight': 4.809731263228651, 'decreased_goal_multiplier': 1.0, 'terminal_weight': 190.69328545005965, 'jiggle_weight': 4.3421529618245165, 'velocity_weight': 63.79805855833945}
[mppi] tuning finished
[mppi] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-diff-drive-2026-12-27-06-44-56/mppi_config.xml
[mppi] scenario 1/3: circle-scenario-unc started
[mppi_rl] tuning started
[mppi] scenario 1/3: circle-scenario-unc finished
[mppi] scenario 2/3: circle-layered-scenario-unc started
```
