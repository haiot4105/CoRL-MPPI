# Tuning progress

Updated: 2026-12-27 12:47:32 MSK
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

- Finished trials: 892
- Complete: 40
- Pruned: 852
- Failed: 0
- Trials created: 895
- Trials reporting steps: 192
- Mean step: 39.77 / 45
- Step range: 15 to 45
- Best completed value: 5.93734

## Diff-drive

### diff-drive mppi

- Finished trials: 770
- Complete: 10
- Pruned: 760
- Failed: 0
- Trials created: 834
- Trials reporting steps: 128
- Mean step: 39.24 / 45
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
[mppi] scenario 2/3: circle-layered-car-like-scenario-unc started
[mppi_rl] tuning: 210/100000 trials finished; best=5.937336768497184
[mppi_rl] tuning: 220/100000 trials finished; best=5.937336768497184
[mppi] scenario 2/3: circle-layered-car-like-scenario-unc finished
[mppi] scenario 3/3: corridor-diag-car-like-scenario-unc started
[mppi_rl] tuning: 230/100000 trials finished; best=5.937336768497184
[mppi] scenario 3/3: corridor-diag-car-like-scenario-unc finished
[mppi] finished in 25264.8s; errors: 0
```

## Diff-drive console

```
[mppi] tuning: 160/100000 trials finished; best=5.047427530528181
[mppi] tuning: 170/100000 trials finished; best=5.047427530528181
[mppi] tuning: 180/100000 trials finished; best=5.047427530528181
[mppi] tuning: 190/100000 trials finished; best=5.047427530528181
[mppi] tuning: 200/100000 trials finished; best=5.047427530528181
[mppi] tuning: 210/100000 trials finished; best=5.047427530528181
[mppi] tuning: 220/100000 trials finished; best=5.047427530528181
[mppi] tuning: 230/100000 trials finished; best=5.047427530528181
```
