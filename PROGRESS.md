# Tuning progress

Updated: 2026-12-27 09:01:41 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 3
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

- Finished trials: 897
- Complete: 10
- Pruned: 887
- Failed: 0
- Trials created: 961
- Trials reporting steps: 192
- Mean step: 29.82 / 45
- Step range: 9 to 45
- Best completed value: 22232.5

### car-like mppi_rl

- Finished trials: 745
- Complete: 28
- Pruned: 717
- Failed: 0
- Trials created: 809
- Trials reporting steps: 192
- Mean step: 36.58 / 45
- Step range: 9 to 45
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
- `latest.tgz`

### Diff-drive

- none yet

## Car-like console

```
[mppi] tuning: 120/100000 trials finished; best=22232.539266258107
[mppi_rl] tuning: 70/100000 trials finished; best=6.295255810339798
[mppi] tuning: 130/100000 trials finished; best=22232.539266258107
[mppi] tuning: 140/100000 trials finished; best=22232.539266258107
[mppi] tuning: 150/100000 trials finished; best=22232.539266258107
[mppi_rl] tuning: 80/100000 trials finished; best=6.295255810339798
[mppi] tuning: 160/100000 trials finished; best=22232.539266258107
[mppi] tuning: 170/100000 trials finished; best=22232.539266258107
```

## Diff-drive console

```
[mppi_n_step] tuning: 1210/100000 trials finished; best=6.1308718228317165
[mppi_n_step] tuning: 1220/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 1230/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 1240/100000 trials finished; best=5.906991397397864
[mppi_n_step] best trial #959: value=5.906991397397864; params={'ma_min_dist_weight': 0.11474716580567552, 'ma_av_dist_weight': 2.4629767301383056, 'ma_collision_weight': 10.24654694743986, 'goal_weight': 16.234800409086716, 'decreased_goal_multiplier': 1.0, 'terminal_weight': 213.40826806683756, 'jiggle_weight': 23.72847422752529, 'velocity_weight': 280.1217477110888}
[mppi_n_step] tuning finished
[mppi_n_step] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-diff-drive-2026-12-26-10-00-10/mppi_n_step_config.xml
[mppi_n_step] scenario 1/3: circle-scenario-unc started
```
