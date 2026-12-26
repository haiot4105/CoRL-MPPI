# Tuning progress

Updated: 2026-12-27 02:30:09 MSK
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

- Finished trials: 616
- Complete: 7
- Pruned: 609
- Failed: 0
- Trials created: 680
- Trials reporting steps: 128
- Mean step: 30.38 / 45
- Step range: 15 to 45
- Best completed value: 44454.3

### car-like mppi_rl

- Finished trials: 572
- Complete: 25
- Pruned: 547
- Failed: 0
- Trials created: 636
- Trials reporting steps: 128
- Mean step: 35.70 / 45
- Step range: 15 to 45
- Best completed value: 6.29526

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

- Finished trials: 247
- Complete: 6
- Pruned: 241
- Failed: 0
- Trials created: 248
- Trials reporting steps: 32
- Mean step: 43.22 / 45
- Step range: 36 to 45
- Best completed value: 3.30219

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
[mppi_rl] tuning: 120/100000 trials finished; best=6.295255810339798
[mppi] tuning: 190/100000 trials finished; best=44454.3440550314
[mppi_rl] tuning: 130/100000 trials finished; best=6.295255810339798
[mppi] tuning: 200/100000 trials finished; best=44454.3440550314
[mppi_rl] tuning: 140/100000 trials finished; best=6.295255810339798
[mppi] tuning: 210/100000 trials finished; best=44454.3440550314
[mppi] tuning: 220/100000 trials finished; best=44454.3440550314
[mppi_rl] tuning: 150/100000 trials finished; best=6.295255810339798
```

## Diff-drive console

```
[mppi_rl] tuning: 170/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 180/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 190/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 200/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 210/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 220/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 230/100000 trials finished; best=3.3021867588386757
[mppi_rl] tuning: 240/100000 trials finished; best=3.3021867588386757
```
