# Tuning progress

Updated: 2026-12-28 01:20:43 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 5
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

- Finished trials: 2310
- Complete: 17
- Pruned: 2293
- Failed: 0
- Trials created: 2374
- Trials reporting steps: 320
- Mean step: 27.85 / 45
- Step range: 6 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1146
- Complete: 46
- Pruned: 1100
- Failed: 0
- Trials created: 1210
- Trials reporting steps: 320
- Mean step: 38.55 / 45
- Step range: 14 to 45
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

- Finished trials: 1679
- Complete: 17
- Pruned: 1662
- Failed: 0
- Trials created: 1743
- Trials reporting steps: 128
- Mean step: 31.38 / 45
- Step range: 14 to 45
- Best completed value: 5.73004

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `chunk-02-20261227-054328.tgz`
- `chunk-03-20261227-134451.tgz`
- `chunk-04-20261227-221021.tgz`
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `latest.tgz`

## Car-like console

```
[mppi] tuning: 340/100000 trials finished; best=10.542678023301546
[mppi] tuning: 350/100000 trials finished; best=10.542678023301546
[mppi] tuning: 360/100000 trials finished; best=10.542678023301546
[mppi] tuning: 370/100000 trials finished; best=10.542678023301546
[mppi_rl] tuning: 50/100000 trials finished; best=5.916680669864517
[mppi] tuning: 380/100000 trials finished; best=10.542678023301546
[mppi] tuning: 390/100000 trials finished; best=10.542678023301546
[mppi] tuning: 400/100000 trials finished; best=10.542678023301546
```

## Diff-drive console

```
[mppi_n_step] tuning: 360/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 370/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 380/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 390/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 400/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 410/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 420/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 430/100000 trials finished; best=5.73004359853545
```
