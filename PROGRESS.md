# Tuning progress

Updated: 2026-12-27 13:32:42 MSK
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

- Finished trials: 895
- Complete: 40
- Pruned: 855
- Failed: 0
- Trials created: 895
- Trials reporting steps: 192
- Mean step: 39.78 / 45
- Step range: 15 to 45
- Best completed value: 5.93734

## Diff-drive

### diff-drive mppi

- Finished trials: 840
- Complete: 10
- Pruned: 830
- Failed: 0
- Trials created: 904
- Trials reporting steps: 128
- Mean step: 40.09 / 45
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

- `chunk-01-20261227-094452.tgz`
- `latest.tgz`

## Car-like console

```
[mppi_rl] best trial #830: value=5.937336768497184; params={'ma_min_dist_weight': 587.841639930116, 'ma_av_dist_weight': 2.419508736873675, 'ma_collision_weight': 386.92736115744714, 'goal_weight': 732.976704361122, 'decreased_goal_multiplier': 0.001, 'terminal_weight': 143.14129010634866, 'jiggle_weight': 24.687037423959428, 'velocity_weight': 186.43382456942777}
[mppi_rl] tuning finished
[mppi_rl] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-27-02-43-32/mppi_rl_config.xml
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc started
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc finished
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc started
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc finished
[mppi_rl] scenario 3/3: corridor-diag-car-like-scenario-unc started
```

## Diff-drive console

```
[mppi] tuning: 230/100000 trials finished; best=5.047427530528181
[mppi] tuning: 240/100000 trials finished; best=5.047427530528181
[mppi] tuning: 250/100000 trials finished; best=5.047427530528181
[mppi] tuning: 260/100000 trials finished; best=5.047427530528181
[mppi] tuning: 270/100000 trials finished; best=5.047427530528181
[mppi] tuning: 280/100000 trials finished; best=5.047427530528181
[mppi] tuning: 290/100000 trials finished; best=5.047427530528181
[mppi] tuning: 300/100000 trials finished; best=5.047427530528181
```
