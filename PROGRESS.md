# Tuning progress

Updated: 2026-12-28 05:51:55 MSK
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

- Finished trials: 1310
- Complete: 54
- Pruned: 1256
- Failed: 0
- Trials created: 1310
- Trials reporting steps: 320
- Mean step: 40.71 / 45
- Step range: 15 to 45
- Best completed value: 5.91236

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
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `latest.tgz`

## Car-like console

```
[mppi_rl] tuning: 200/100000 trials finished; best=5.912361153082854
[mppi_rl] tuning: 210/100000 trials finished; best=5.912361153082854
[mppi_rl] best trial #1269: value=5.912361153082854; params={'ma_min_dist_weight': 373.2108503880093, 'ma_av_dist_weight': 1.1199790964188778, 'ma_collision_weight': 205.7980619218361, 'goal_weight': 698.8840520396135, 'decreased_goal_multiplier': 0.001, 'terminal_weight': 91.44113314722063, 'jiggle_weight': 20.759813681623772, 'velocity_weight': 322.620357793418}
[mppi_rl] tuning finished
[mppi_rl] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-27-19-10-26/mppi_rl_config.xml
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc started
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc finished
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc started
```

## Diff-drive console

```
[mppi_n_step] tuning: 1160/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 1170/100000 trials finished; best=5.627546335350506
[mppi_n_step] best trial #1645: value=5.627546335350506; params={'ma_min_dist_weight': 0.12258316910398988, 'ma_av_dist_weight': 61.59974559141179, 'ma_collision_weight': 34.41392998066043, 'goal_weight': 4.1609157264262135, 'decreased_goal_multiplier': 1.0, 'terminal_weight': 123.65310072982942, 'jiggle_weight': 19.973975983538686, 'velocity_weight': 174.32578813072138}
[mppi_n_step] tuning finished
[mppi_n_step] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-diff-drive-2026-12-27-06-44-56/mppi_n_step_config.xml
[mppi_n_step] scenario 1/3: circle-scenario-unc started
[mppi_n_step] scenario 1/3: circle-scenario-unc finished
[mppi_n_step] scenario 2/3: circle-layered-scenario-unc started
```
