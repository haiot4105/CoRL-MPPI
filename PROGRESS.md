# Tuning progress

Updated: 2026-12-28 13:23:54 MSK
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

- Finished trials: 1473
- Complete: 59
- Pruned: 1414
- Failed: 0
- Trials created: 1512
- Trials reporting steps: 384
- Mean step: 40.78 / 45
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

- Finished trials: 497
- Complete: 42
- Pruned: 455
- Failed: 0
- Trials created: 529
- Trials reporting steps: 96
- Mean step: 41.89 / 45
- Step range: 24 to 45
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
[mppi] tuning: 910/100000 trials finished; best=10.542678023301546
[mppi] best trial #1874: value=10.542678023301546; params={'ma_min_dist_weight': 508.623735844765, 'ma_av_dist_weight': 26.64401194283479, 'ma_collision_weight': 1017.1423051962684, 'goal_weight': 3.8434291170916994, 'decreased_goal_multiplier': 1.0, 'terminal_weight': 520.1190145608183, 'jiggle_weight': 75.77922159612548, 'velocity_weight': 319.294030358881}
[mppi] tuning finished
[mppi] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-28-03-33-59/mppi_config.xml
[mppi] scenario 1/3: circle-car-like-scenario-unc started
[mppi_rl] tuning: 160/100000 trials finished; best=5.912361153082854
[mppi] scenario 1/3: circle-car-like-scenario-unc finished
[mppi] scenario 2/3: circle-layered-car-like-scenario-unc started
```

## Diff-drive console

```
[mppi] scenario 1/3: circle-scenario-unc started
[mppi_rl] tuning started
[mppi] scenario 1/3: circle-scenario-unc finished
[mppi] scenario 2/3: circle-layered-scenario-unc started
[mppi] scenario 2/3: circle-layered-scenario-unc finished
[mppi] scenario 3/3: corridor-diag-scenario-unc started
[mppi] scenario 3/3: corridor-diag-scenario-unc finished
[mppi] finished in 24454.9s; errors: 0
```
