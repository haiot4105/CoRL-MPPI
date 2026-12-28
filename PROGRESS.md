# Tuning progress

Updated: 2026-12-28 04:36:36 MSK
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

- Finished trials: 2733
- Complete: 17
- Pruned: 2716
- Failed: 0
- Trials created: 2734
- Trials reporting steps: 320
- Mean step: 29.13 / 45
- Step range: 11 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1254
- Complete: 49
- Pruned: 1205
- Failed: 0
- Trials created: 1310
- Trials reporting steps: 320
- Mean step: 40.33 / 45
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

- Finished trials: 2290
- Complete: 19
- Pruned: 2271
- Failed: 0
- Trials created: 2354
- Trials reporting steps: 128
- Mean step: 36.00 / 45
- Step range: 18 to 45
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
[mppi] tuning: 760/100000 trials finished; best=10.542678023301546
[mppi] tuning: 770/100000 trials finished; best=10.542678023301546
[mppi] tuning: 780/100000 trials finished; best=10.542678023301546
[mppi] tuning: 790/100000 trials finished; best=10.542678023301546
[mppi] tuning: 800/100000 trials finished; best=10.542678023301546
[mppi] tuning: 810/100000 trials finished; best=10.542678023301546
[mppi] tuning: 820/100000 trials finished; best=10.542678023301546
[mppi_rl] tuning: 160/100000 trials finished; best=5.916680669864517
```

## Diff-drive console

```
[mppi_n_step] tuning: 970/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 980/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 990/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 1000/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 1010/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 1020/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 1030/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 1040/100000 trials finished; best=5.627546335350506
```
