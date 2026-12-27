# Tuning progress

Updated: 2026-12-27 23:50:19 MSK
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

- Finished trials: 2103
- Complete: 17
- Pruned: 2086
- Failed: 0
- Trials created: 2167
- Trials reporting steps: 320
- Mean step: 26.85 / 45
- Step range: 6 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1123
- Complete: 46
- Pruned: 1077
- Failed: 0
- Trials created: 1187
- Trials reporting steps: 320
- Mean step: 36.02 / 45
- Step range: 9 to 45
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

- Finished trials: 1386
- Complete: 15
- Pruned: 1371
- Failed: 0
- Trials created: 1450
- Trials reporting steps: 128
- Mean step: 26.06 / 45
- Step range: 5 to 45
- Best completed value: 5.90699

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
[mppi_rl] tuning: 20/100000 trials finished; best=5.916680669864517
[mppi] tuning: 130/100000 trials finished; best=10.542678023301546
[mppi] tuning: 140/100000 trials finished; best=10.542678023301546
[mppi] tuning: 150/100000 trials finished; best=10.542678023301546
[mppi] tuning: 160/100000 trials finished; best=10.542678023301546
[mppi] tuning: 170/100000 trials finished; best=10.542678023301546
[mppi] tuning: 180/100000 trials finished; best=10.542678023301546
[mppi] tuning: 190/100000 trials finished; best=10.542678023301546
```

## Diff-drive console

```
[mppi_n_step] tuning: 80/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 90/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 100/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 110/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 120/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 130/100000 trials finished; best=5.906991397397864
[mppi_rl] scenario 2/3: circle-layered-scenario-unc finished
[mppi_rl] scenario 3/3: corridor-diag-scenario-unc started
```
