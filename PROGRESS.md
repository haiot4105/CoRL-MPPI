# Tuning progress

Updated: 2026-12-27 09:31:48 MSK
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

- Finished trials: 938
- Complete: 11
- Pruned: 927
- Failed: 0
- Trials created: 1002
- Trials reporting steps: 192
- Mean step: 30.32 / 45
- Step range: 11 to 45
- Best completed value: 22232.4

### car-like mppi_rl

- Finished trials: 781
- Complete: 33
- Pruned: 748
- Failed: 0
- Trials created: 845
- Trials reporting steps: 192
- Mean step: 37.54 / 45
- Step range: 9 to 45
- Best completed value: 6.14848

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
[mppi_rl] tuning: 90/100000 trials finished; best=6.295255810339798
[mppi] tuning: 180/100000 trials finished; best=22232.539266258107
[mppi_rl] tuning: 100/100000 trials finished; best=6.148475051289788
[mppi_rl] tuning: 110/100000 trials finished; best=6.148475051289788
[mppi] tuning: 190/100000 trials finished; best=22232.418955262732
[mppi] tuning: 200/100000 trials finished; best=22232.418955262732
[mppi_rl] tuning: 120/100000 trials finished; best=6.148475051289788
[mppi] tuning: 210/100000 trials finished; best=22232.418955262732
```

## Diff-drive console

```
[mppi_n_step] tuning: 1230/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 1240/100000 trials finished; best=5.906991397397864
[mppi_n_step] best trial #959: value=5.906991397397864; params={'ma_min_dist_weight': 0.11474716580567552, 'ma_av_dist_weight': 2.4629767301383056, 'ma_collision_weight': 10.24654694743986, 'goal_weight': 16.234800409086716, 'decreased_goal_multiplier': 1.0, 'terminal_weight': 213.40826806683756, 'jiggle_weight': 23.72847422752529, 'velocity_weight': 280.1217477110888}
[mppi_n_step] tuning finished
[mppi_n_step] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-diff-drive-2026-12-26-10-00-10/mppi_n_step_config.xml
[mppi_n_step] scenario 1/3: circle-scenario-unc started
[mppi_n_step] scenario 1/3: circle-scenario-unc finished
[mppi_n_step] scenario 2/3: circle-layered-scenario-unc started
```
