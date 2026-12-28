# Tuning progress

Updated: 2026-12-28 04:51:40 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 5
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

- Finished trials: 2734
- Complete: 17
- Pruned: 2717
- Failed: 0
- Trials created: 2734
- Trials reporting steps: 320
- Mean step: 29.13 / 45
- Step range: 11 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1262
- Complete: 49
- Pruned: 1213
- Failed: 0
- Trials created: 1310
- Trials reporting steps: 320
- Mean step: 40.37 / 45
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

- Finished trials: 496
- Complete: 42
- Pruned: 454
- Failed: 0
- Trials created: 496
- Trials reporting steps: 64
- Mean step: 43.98 / 45
- Step range: 36 to 45
- Best completed value: 3.08024

### diff-drive mppi_n_step

- Finished trials: 2343
- Complete: 19
- Pruned: 2324
- Failed: 0
- Trials created: 2407
- Trials reporting steps: 128
- Mean step: 36.10 / 45
- Step range: 18 to 45
- Best completed value: 5.62755

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `chunk-02-20261227-054328.tgz`
- `chunk-03-20261227-134451.tgz`
- `chunk-04-20261227-221021.tgz`
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `latest.tgz`

## Car-like console

```
[mppi_rl] tuning: 160/100000 trials finished; best=5.916680669864517
[mppi] tuning: 830/100000 trials finished; best=10.542678023301546
[mppi] best trial #1874: value=10.542678023301546; params={'ma_min_dist_weight': 508.623735844765, 'ma_av_dist_weight': 26.64401194283479, 'ma_collision_weight': 1017.1423051962684, 'goal_weight': 3.8434291170916994, 'decreased_goal_multiplier': 1.0, 'terminal_weight': 520.1190145608183, 'jiggle_weight': 75.77922159612548, 'velocity_weight': 319.294030358881}
[mppi] tuning finished
[mppi] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-27-19-10-26/mppi_config.xml
[mppi] scenario 1/3: circle-car-like-scenario-unc started
[mppi] scenario 1/3: circle-car-like-scenario-unc finished
[mppi] scenario 2/3: circle-layered-car-like-scenario-unc started
```

## Diff-drive console

```
[mppi_n_step] tuning: 1020/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 1030/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 1040/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 1050/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 1060/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 1070/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 1080/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 1090/100000 trials finished; best=5.627546335350506
```
