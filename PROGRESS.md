# Tuning progress

Updated: 2026-12-28 14:54:18 MSK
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

- Finished trials: 3649
- Complete: 17
- Pruned: 3632
- Failed: 0
- Trials created: 3649
- Trials reporting steps: 384
- Mean step: 27.94 / 45
- Step range: 6 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1512
- Complete: 63
- Pruned: 1449
- Failed: 0
- Trials created: 1512
- Trials reporting steps: 384
- Mean step: 41.02 / 45
- Step range: 15 to 45
- Best completed value: 5.86998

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

- Finished trials: 576
- Complete: 56
- Pruned: 520
- Failed: 0
- Trials created: 608
- Trials reporting steps: 96
- Mean step: 44.04 / 45
- Step range: 36 to 45
- Best completed value: 3.065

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
[mppi_rl] best trial #1455: value=5.869980879836595; params={'ma_min_dist_weight': 361.9000162496437, 'ma_av_dist_weight': 3.5276454927270544, 'ma_collision_weight': 340.8131328510019, 'goal_weight': 834.2713599392496, 'decreased_goal_multiplier': 0.001, 'terminal_weight': 48.29983023466569, 'jiggle_weight': 17.502190176195747, 'velocity_weight': 482.96689159159047}
[mppi_rl] tuning finished
[mppi_rl] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-28-03-33-59/mppi_rl_config.xml
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc started
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc finished
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc started
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc finished
[mppi_rl] scenario 3/3: corridor-diag-car-like-scenario-unc started
```

## Diff-drive console

```
[mppi_rl] tuning: 10/100000 trials finished; best=3.0802361721730342
[mppi_rl] tuning: 20/100000 trials finished; best=3.0802361721730342
[mppi_rl] tuning: 30/100000 trials finished; best=3.0802361721730342
[mppi_rl] tuning: 40/100000 trials finished; best=3.0802361721730342
[mppi_rl] tuning: 50/100000 trials finished; best=3.064999530189088
[mppi_rl] tuning: 60/100000 trials finished; best=3.064999530189088
[mppi_rl] tuning: 70/100000 trials finished; best=3.064999530189088
[mppi_rl] tuning: 80/100000 trials finished; best=3.064999530189088
```
