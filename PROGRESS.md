# Tuning progress

Updated: 2026-12-27 20:19:24 MSK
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

- Finished trials: 1902
- Complete: 15
- Pruned: 1887
- Failed: 0
- Trials created: 1904
- Trials reporting steps: 256
- Mean step: 30.47 / 45
- Step range: 11 to 45
- Best completed value: 10.755

### car-like mppi_rl

- Finished trials: 1045
- Complete: 45
- Pruned: 1000
- Failed: 0
- Trials created: 1094
- Trials reporting steps: 256
- Mean step: 40.03 / 45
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

- Finished trials: 379
- Complete: 17
- Pruned: 362
- Failed: 0
- Trials created: 411
- Trials reporting steps: 64
- Mean step: 43.62 / 45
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
[mppi] tuning: 670/100000 trials finished; best=10.755002627665485
[mppi] tuning: 680/100000 trials finished; best=10.755002627665485
[mppi] tuning: 690/100000 trials finished; best=10.755002627665485
[mppi] tuning: 700/100000 trials finished; best=10.755002627665485
[mppi] tuning: 710/100000 trials finished; best=10.755002627665485
[mppi_rl] tuning: 140/100000 trials finished; best=5.916680669864517
[mppi] tuning: 720/100000 trials finished; best=10.755002627665485
[mppi_rl] tuning: 150/100000 trials finished; best=5.916680669864517
```

## Diff-drive console

```
[mppi_rl] tuning: 60/100000 trials finished; best=3.19861488884796
[mppi_rl] tuning: 70/100000 trials finished; best=3.19861488884796
[mppi_rl] tuning: 80/100000 trials finished; best=3.19861488884796
[mppi_rl] tuning: 90/100000 trials finished; best=3.19861488884796
[mppi_rl] tuning: 100/100000 trials finished; best=3.19861488884796
[mppi_rl] tuning: 110/100000 trials finished; best=3.19861488884796
[mppi_rl] tuning: 120/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 130/100000 trials finished; best=3.143279398063525
```
