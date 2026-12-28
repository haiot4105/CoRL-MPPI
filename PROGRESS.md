# Tuning progress

Updated: 2026-12-28 10:08:00 MSK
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

- Finished trials: 3231
- Complete: 17
- Pruned: 3214
- Failed: 0
- Trials created: 3295
- Trials reporting steps: 384
- Mean step: 26.94 / 45
- Step range: 6 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1382
- Complete: 57
- Pruned: 1325
- Failed: 0
- Trials created: 1446
- Trials reporting steps: 384
- Mean step: 39.87 / 45
- Step range: 15 to 45
- Best completed value: 5.91236

## Diff-drive

### diff-drive mppi

- Finished trials: 1612
- Complete: 16
- Pruned: 1596
- Failed: 0
- Trials created: 1676
- Trials reporting steps: 192
- Mean step: 40.41 / 45
- Step range: 18 to 45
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
- `chunk-05-20261228-063354.tgz`
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `chunk-02-20261228-060818.tgz`
- `latest.tgz`

## Car-like console

```
[mppi] tuning: 450/100000 trials finished; best=10.542678023301546
[mppi_rl] tuning: 50/100000 trials finished; best=5.912361153082854
[mppi] tuning: 460/100000 trials finished; best=10.542678023301546
[mppi] tuning: 470/100000 trials finished; best=10.542678023301546
[mppi] tuning: 480/100000 trials finished; best=10.542678023301546
[mppi_rl] tuning: 60/100000 trials finished; best=5.912361153082854
[mppi] tuning: 490/100000 trials finished; best=10.542678023301546
[mppi_rl] tuning: 70/100000 trials finished; best=5.912361153082854
```

## Diff-drive console

```
[mppi] tuning: 420/100000 trials finished; best=5.042174951012285
[mppi] tuning: 430/100000 trials finished; best=5.042174951012285
[mppi] tuning: 440/100000 trials finished; best=5.042174951012285
[mppi] tuning: 450/100000 trials finished; best=5.042174951012285
[mppi] tuning: 460/100000 trials finished; best=5.042174951012285
[mppi] tuning: 470/100000 trials finished; best=5.042174951012285
[mppi] tuning: 480/100000 trials finished; best=5.042174951012285
[mppi] tuning: 490/100000 trials finished; best=5.042174951012285
```
