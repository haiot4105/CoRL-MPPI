# Tuning progress

Updated: 2026-12-27 12:17:26 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 3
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

- Finished trials: 1173
- Complete: 13
- Pruned: 1160
- Failed: 0
- Trials created: 1173
- Trials reporting steps: 192
- Mean step: 32.17 / 45
- Step range: 15 to 45
- Best completed value: 11.0495

### car-like mppi_rl

- Finished trials: 857
- Complete: 38
- Pruned: 819
- Failed: 0
- Trials created: 895
- Trials reporting steps: 192
- Mean step: 39.38 / 45
- Step range: 15 to 45
- Best completed value: 5.93734

## Diff-drive

### diff-drive mppi

- Finished trials: 722
- Complete: 10
- Pruned: 712
- Failed: 0
- Trials created: 786
- Trials reporting steps: 128
- Mean step: 38.86 / 45
- Step range: 21 to 45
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

- `chunk-01-20261227-094452.tgz`
- `latest.tgz`

## Car-like console

```
[mppi] tuning: 430/100000 trials finished; best=11.04946805871535
[mppi] tuning: 440/100000 trials finished; best=11.04946805871535
[mppi_rl] tuning: 190/100000 trials finished; best=6.148475051289788
[mppi] best trial #998: value=11.04946805871535; params={'ma_min_dist_weight': 835.3223992267556, 'ma_av_dist_weight': 0.26685716734742326, 'ma_collision_weight': 2986.954627074445, 'goal_weight': 129.69696285647967, 'decreased_goal_multiplier': 1.0, 'terminal_weight': 716.5140870462858, 'jiggle_weight': 65.03671481101472, 'velocity_weight': 279.34160273748347}
[mppi] tuning finished
[mppi] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-27-02-43-32/mppi_config.xml
[mppi] scenario 1/3: circle-car-like-scenario-unc started
[mppi_rl] tuning: 200/100000 trials finished; best=5.937336768497184
```

## Diff-drive console

```
[mppi] tuning: 120/100000 trials finished; best=5.047427530528181
[mppi] tuning: 130/100000 trials finished; best=5.047427530528181
[mppi] tuning: 140/100000 trials finished; best=5.047427530528181
[mppi] tuning: 150/100000 trials finished; best=5.047427530528181
[mppi] tuning: 160/100000 trials finished; best=5.047427530528181
[mppi] tuning: 170/100000 trials finished; best=5.047427530528181
[mppi] tuning: 180/100000 trials finished; best=5.047427530528181
[mppi] tuning: 190/100000 trials finished; best=5.047427530528181
```
