# Tuning progress

Updated: 2026-12-28 07:07:13 MSK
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

- Finished trials: 2802
- Complete: 17
- Pruned: 2785
- Failed: 0
- Trials created: 2866
- Trials reporting steps: 384
- Mean step: 25.31 / 45
- Step range: 3 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1315
- Complete: 54
- Pruned: 1261
- Failed: 0
- Trials created: 1379
- Trials reporting steps: 384
- Mean step: 35.19 / 45
- Step range: 5 to 45
- Best completed value: 5.91236

## Diff-drive

### diff-drive mppi

- Finished trials: 1204
- Complete: 14
- Pruned: 1190
- Failed: 0
- Trials created: 1268
- Trials reporting steps: 192
- Mean step: 34.18 / 45
- Step range: 9 to 45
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
[mppi] tuning started
[mppi_rl] tuning started
[mppi] tuning: 10/100000 trials finished; best=10.542678023301546
[mppi] tuning: 20/100000 trials finished; best=10.542678023301546
[mppi] tuning: 30/100000 trials finished; best=10.542678023301546
[mppi] tuning: 40/100000 trials finished; best=10.542678023301546
[mppi] tuning: 50/100000 trials finished; best=10.542678023301546
[mppi] tuning: 60/100000 trials finished; best=10.542678023301546
```

## Diff-drive console

```
[mppi] tuning: 10/100000 trials finished; best=5.042174951012285
[mppi] tuning: 20/100000 trials finished; best=5.042174951012285
[mppi] tuning: 30/100000 trials finished; best=5.042174951012285
[mppi] tuning: 40/100000 trials finished; best=5.042174951012285
[mppi] tuning: 50/100000 trials finished; best=5.042174951012285
[mppi] tuning: 60/100000 trials finished; best=5.042174951012285
[mppi] tuning: 70/100000 trials finished; best=5.042174951012285
[mppi] tuning: 80/100000 trials finished; best=5.042174951012285
```
