# Tuning progress

Updated: 2026-12-27 16:03:18 MSK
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

- Finished trials: 1438
- Complete: 13
- Pruned: 1425
- Failed: 0
- Trials created: 1502
- Trials reporting steps: 256
- Mean step: 27.91 / 45
- Step range: 6 to 45
- Best completed value: 11.0495

### car-like mppi_rl

- Finished trials: 936
- Complete: 40
- Pruned: 896
- Failed: 0
- Trials created: 1000
- Trials reporting steps: 256
- Mean step: 35.86 / 45
- Step range: 6 to 45
- Best completed value: 5.93734

## Diff-drive

### diff-drive mppi

- Finished trials: 1092
- Complete: 12
- Pruned: 1080
- Failed: 0
- Trials created: 1116
- Trials reporting steps: 128
- Mean step: 40.73 / 45
- Step range: 23 to 45
- Best completed value: 5.04217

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
- `chunk-03-20261227-134451.tgz`
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `latest.tgz`

## Car-like console

```
[mppi] tuning: 200/100000 trials finished; best=11.04946805871535
[mppi] tuning: 210/100000 trials finished; best=11.04946805871535
[mppi] tuning: 220/100000 trials finished; best=11.04946805871535
[mppi] tuning: 230/100000 trials finished; best=11.04946805871535
[mppi] tuning: 240/100000 trials finished; best=11.04946805871535
[mppi] tuning: 250/100000 trials finished; best=11.04946805871535
[mppi_rl] tuning: 40/100000 trials finished; best=5.937336768497184
[mppi] tuning: 260/100000 trials finished; best=11.04946805871535
```

## Diff-drive console

```
[mppi] tuning: 490/100000 trials finished; best=5.042174951012285
[mppi] tuning: 500/100000 trials finished; best=5.042174951012285
[mppi] tuning: 510/100000 trials finished; best=5.042174951012285
[mppi] tuning: 520/100000 trials finished; best=5.042174951012285
[mppi] tuning: 530/100000 trials finished; best=5.042174951012285
[mppi] tuning: 540/100000 trials finished; best=5.042174951012285
[mppi] tuning: 550/100000 trials finished; best=5.042174951012285
[mppi] tuning: 560/100000 trials finished; best=5.042174951012285
```
