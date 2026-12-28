# Tuning progress

Updated: 2026-12-28 03:36:19 MSK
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

- Finished trials: 2585
- Complete: 17
- Pruned: 2568
- Failed: 0
- Trials created: 2649
- Trials reporting steps: 320
- Mean step: 28.72 / 45
- Step range: 6 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1231
- Complete: 49
- Pruned: 1182
- Failed: 0
- Trials created: 1295
- Trials reporting steps: 320
- Mean step: 40.13 / 45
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

- Finished trials: 2090
- Complete: 19
- Pruned: 2071
- Failed: 0
- Trials created: 2154
- Trials reporting steps: 128
- Mean step: 35.44 / 45
- Step range: 15 to 45
- Best completed value: 5.62755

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
[mppi] tuning: 620/100000 trials finished; best=10.542678023301546
[mppi] tuning: 630/100000 trials finished; best=10.542678023301546
[mppi] tuning: 640/100000 trials finished; best=10.542678023301546
[mppi] tuning: 650/100000 trials finished; best=10.542678023301546
[mppi_rl] tuning: 130/100000 trials finished; best=5.916680669864517
[mppi] tuning: 660/100000 trials finished; best=10.542678023301546
[mppi] tuning: 670/100000 trials finished; best=10.542678023301546
[mppi] tuning: 680/100000 trials finished; best=10.542678023301546
```

## Diff-drive console

```
[mppi_n_step] tuning: 770/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 780/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 790/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 800/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 810/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 820/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 830/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 840/100000 trials finished; best=5.627546335350506
```
