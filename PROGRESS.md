# Tuning progress

Updated: 2026-12-27 00:44:44 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 2
Diff-drive chunk: 1

## Settings

- Car-like: mppi and mppi_rl in parallel, n_jobs 64
- Diff-drive: mppi, mppi_rl, and mppi_n_step, one algorithm at a time
- Diff-drive n_jobs: 64, 32, and 64
- Both searches use 45 simulations per trial and 6-hour chunks
- Simulation threads: 4
- After each chunk: evaluate, zip results, push the archive to this branch

## Car-like

### car-like mppi

- Finished trials: 521
- Complete: 6
- Pruned: 515
- Failed: 0
- Trials created: 585
- Trials reporting steps: 128
- Mean step: 28.60 / 45
- Step range: 13 to 45
- Best completed value: 44454.3

### car-like mppi_rl

- Finished trials: 504
- Complete: 21
- Pruned: 483
- Failed: 0
- Trials created: 568
- Trials reporting steps: 128
- Mean step: 31.29 / 45
- Step range: 12 to 45
- Best completed value: 6.58485

## Diff-drive

### diff-drive mppi

- Finished trials: 531
- Complete: 8
- Pruned: 523
- Failed: 0
- Trials created: 531
- Trials reporting steps: 64
- Mean step: 38.77 / 45
- Step range: 23 to 45
- Best completed value: 5.04743

### diff-drive mppi_rl

- Finished trials: 195
- Complete: 5
- Pruned: 190
- Failed: 0
- Trials created: 227
- Trials reporting steps: 32
- Mean step: 41.62 / 45
- Step range: 36 to 45
- Best completed value: 3.32372

### diff-drive mppi_n_step

- Finished trials: 0
- Complete: 0
- Pruned: 0
- Failed: 0
- Trials created: 0
- Trials reporting steps: 0
- Mean step: 0.00 / 45
- Step range: None to None
- Best completed value: none yet

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `latest.tgz`

### Diff-drive

- none yet

## Car-like console

```
[mppi_rl] tuning: 60/100000 trials finished; best=6.584846354684287
[mppi] tuning: 90/100000 trials finished; best=44454.3440550314
[mppi_rl] tuning: 70/100000 trials finished; best=6.584846354684287
[mppi] tuning: 100/100000 trials finished; best=44454.3440550314
[mppi] tuning: 110/100000 trials finished; best=44454.3440550314
[mppi_rl] tuning: 80/100000 trials finished; best=6.584846354684287
[mppi] tuning: 120/100000 trials finished; best=44454.3440550314
[mppi] tuning: 130/100000 trials finished; best=44454.3440550314
```

## Diff-drive console

```
[mppi_rl] tuning: 120/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 130/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 140/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 150/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 160/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 170/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 180/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 190/100000 trials finished; best=3.3237214141122347
```
