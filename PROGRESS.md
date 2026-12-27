# Tuning progress

Updated: 2026-12-27 20:49:33 MSK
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

- Finished trials: 1071
- Complete: 45
- Pruned: 1026
- Failed: 0
- Trials created: 1094
- Trials reporting steps: 256
- Mean step: 40.17 / 45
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

- Finished trials: 389
- Complete: 18
- Pruned: 371
- Failed: 0
- Trials created: 421
- Trials reporting steps: 64
- Mean step: 43.66 / 45
- Step range: 36 to 45
- Best completed value: 3.14328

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
[mppi] best trial #1874: value=10.542678023301546; params={'ma_min_dist_weight': 508.623735844765, 'ma_av_dist_weight': 26.64401194283479, 'ma_collision_weight': 1017.1423051962684, 'goal_weight': 3.8434291170916994, 'decreased_goal_multiplier': 1.0, 'terminal_weight': 520.1190145608183, 'jiggle_weight': 75.77922159612548, 'velocity_weight': 319.294030358881}
[mppi] tuning finished
[mppi] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-27-10-44-57/mppi_config.xml
[mppi] scenario 1/3: circle-car-like-scenario-unc started
[mppi_rl] tuning: 160/100000 trials finished; best=5.916680669864517
[mppi] scenario 1/3: circle-car-like-scenario-unc finished
[mppi] scenario 2/3: circle-layered-car-like-scenario-unc started
[mppi_rl] tuning: 170/100000 trials finished; best=5.916680669864517
```

## Diff-drive console

```
[mppi_rl] tuning: 70/100000 trials finished; best=3.19861488884796
[mppi_rl] tuning: 80/100000 trials finished; best=3.19861488884796
[mppi_rl] tuning: 90/100000 trials finished; best=3.19861488884796
[mppi_rl] tuning: 100/100000 trials finished; best=3.19861488884796
[mppi_rl] tuning: 110/100000 trials finished; best=3.19861488884796
[mppi_rl] tuning: 120/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 130/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 140/100000 trials finished; best=3.143279398063525
```
