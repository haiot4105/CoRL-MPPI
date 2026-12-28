# Tuning progress

Updated: 2026-12-28 12:38:41 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 6
Diff-drive chunk: 3

## Settings

- Car-like: mppi and mppi_rl in parallel, n_jobs 64
- Diff-drive: mppi, mppi_rl, and mppi_n_step, one algorithm at a time
- Diff-drive n_jobs: 64, 32, and 64
- Both searches use 45 simulations per trial and 6-hour chunks
- Simulation threads: 4
- After each chunk: evaluate, zip results, push the archive to this branch

## Car-like

### car-like mppi

- Finished trials: 3601
- Complete: 17
- Pruned: 3584
- Failed: 0
- Trials created: 3649
- Trials reporting steps: 384
- Mean step: 27.58 / 45
- Step range: 6 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1451
- Complete: 59
- Pruned: 1392
- Failed: 0
- Trials created: 1512
- Trials reporting steps: 384
- Mean step: 40.62 / 45
- Step range: 15 to 45
- Best completed value: 5.91236

## Diff-drive

### diff-drive mppi

- Finished trials: 1990
- Complete: 18
- Pruned: 1972
- Failed: 0
- Trials created: 1990
- Trials reporting steps: 192
- Mean step: 41.43 / 45
- Step range: 23 to 45
- Best completed value: 5.04217

### diff-drive mppi_rl

- Finished trials: 496
- Complete: 42
- Pruned: 454
- Failed: 0
- Trials created: 528
- Trials reporting steps: 96
- Mean step: 30.71 / 45
- Step range: 2 to 45
- Best completed value: 3.08024

### diff-drive mppi_n_step

- Finished trials: 2422
- Complete: 21
- Pruned: 2401
- Failed: 0
- Trials created: 2422
- Trials reporting steps: 128
- Mean step: 36.56 / 45
- Step range: 18 to 45
- Best completed value: 5.62755

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `chunk-02-20261227-054328.tgz`
- `chunk-03-20261227-134451.tgz`
- `chunk-04-20261227-221021.tgz`
- `chunk-05-20261228-063354.tgz`
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `chunk-02-20261228-060818.tgz`
- `latest.tgz`

## Car-like console

```
[mppi] tuning: 800/100000 trials finished; best=10.542678023301546
[mppi] tuning: 810/100000 trials finished; best=10.542678023301546
[mppi] tuning: 820/100000 trials finished; best=10.542678023301546
[mppi] tuning: 830/100000 trials finished; best=10.542678023301546
[mppi] tuning: 840/100000 trials finished; best=10.542678023301546
[mppi] tuning: 850/100000 trials finished; best=10.542678023301546
[mppi] tuning: 860/100000 trials finished; best=10.542678023301546
[mppi_rl] tuning: 140/100000 trials finished; best=5.912361153082854
```

## Diff-drive console

```
[mppi] tuning: 870/100000 trials finished; best=5.042174951012285
[mppi] best trial #874: value=5.042174951012285; params={'ma_min_dist_weight': 45.614868360006305, 'ma_av_dist_weight': 887.7189392548984, 'ma_collision_weight': 3027.879962347754, 'goal_weight': 4.809731263228651, 'decreased_goal_multiplier': 1.0, 'terminal_weight': 190.69328545005965, 'jiggle_weight': 4.3421529618245165, 'velocity_weight': 63.79805855833945}
[mppi] tuning finished
[mppi] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-diff-drive-2026-12-28-03-08-24/mppi_config.xml
[mppi] scenario 1/3: circle-scenario-unc started
[mppi_rl] tuning started
[mppi] scenario 1/3: circle-scenario-unc finished
[mppi] scenario 2/3: circle-layered-scenario-unc started
```
