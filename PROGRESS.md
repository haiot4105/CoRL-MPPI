# Tuning progress

Updated: 2026-12-28 04:06:28 MSK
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

- Finished trials: 2662
- Complete: 17
- Pruned: 2645
- Failed: 0
- Trials created: 2726
- Trials reporting steps: 320
- Mean step: 28.89 / 45
- Step range: 6 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1245
- Complete: 49
- Pruned: 1196
- Failed: 0
- Trials created: 1309
- Trials reporting steps: 320
- Mean step: 40.23 / 45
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

- Finished trials: 2184
- Complete: 19
- Pruned: 2165
- Failed: 0
- Trials created: 2248
- Trials reporting steps: 128
- Mean step: 35.73 / 45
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
[mppi] tuning: 700/100000 trials finished; best=10.542678023301546
[mppi_rl] tuning: 140/100000 trials finished; best=5.916680669864517
[mppi] tuning: 710/100000 trials finished; best=10.542678023301546
[mppi] tuning: 720/100000 trials finished; best=10.542678023301546
[mppi] tuning: 730/100000 trials finished; best=10.542678023301546
[mppi] tuning: 740/100000 trials finished; best=10.542678023301546
[mppi] tuning: 750/100000 trials finished; best=10.542678023301546
[mppi_rl] tuning: 150/100000 trials finished; best=5.916680669864517
```

## Diff-drive console

```
[mppi_n_step] tuning: 860/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 870/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 880/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 890/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 900/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 910/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 920/100000 trials finished; best=5.627546335350506
[mppi_n_step] tuning: 930/100000 trials finished; best=5.627546335350506
```
