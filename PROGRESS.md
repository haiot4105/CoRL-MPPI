# Tuning progress

Updated: 2026-12-27 18:18:52 MSK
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

- Finished trials: 1692
- Complete: 14
- Pruned: 1678
- Failed: 0
- Trials created: 1756
- Trials reporting steps: 256
- Mean step: 29.16 / 45
- Step range: 6 to 45
- Best completed value: 10.755

### car-like mppi_rl

- Finished trials: 1001
- Complete: 44
- Pruned: 957
- Failed: 0
- Trials created: 1065
- Trials reporting steps: 256
- Mean step: 39.27 / 45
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

- Finished trials: 310
- Complete: 13
- Pruned: 297
- Failed: 0
- Trials created: 342
- Trials reporting steps: 64
- Mean step: 43.28 / 45
- Step range: 36 to 45
- Best completed value: 3.19861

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
[mppi_rl] tuning: 90/100000 trials finished; best=5.916680669864517
[mppi] tuning: 460/100000 trials finished; best=10.755002627665485
[mppi] tuning: 470/100000 trials finished; best=10.755002627665485
[mppi] tuning: 480/100000 trials finished; best=10.755002627665485
[mppi] tuning: 490/100000 trials finished; best=10.755002627665485
[mppi] tuning: 500/100000 trials finished; best=10.755002627665485
[mppi_rl] tuning: 100/100000 trials finished; best=5.916680669864517
[mppi] tuning: 510/100000 trials finished; best=10.755002627665485
```

## Diff-drive console

```
[mppi] scenario 3/3: corridor-diag-scenario-unc finished
[mppi] finished in 24687.6s; errors: 0
[mppi_rl] tuning: 10/100000 trials finished; best=3.3021867588386757
[mppi_rl] tuning: 20/100000 trials finished; best=3.3021867588386757
[mppi_rl] tuning: 30/100000 trials finished; best=3.3021867588386757
[mppi_rl] tuning: 40/100000 trials finished; best=3.3021867588386757
[mppi_rl] tuning: 50/100000 trials finished; best=3.3021867588386757
[mppi_rl] tuning: 60/100000 trials finished; best=3.19861488884796
```
