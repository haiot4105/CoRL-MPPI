# Tuning progress

Updated: 2026-12-26 14:57:32 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 1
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

- Finished trials: 13
- Complete: 2
- Pruned: 11
- Failed: 0
- Trials created: 77
- Trials reporting steps: 64
- Mean step: 24.64 / 45
- Step range: 13 to 45
- Best completed value: 2.91112e+06

### car-like mppi_rl

- Finished trials: 63
- Complete: 4
- Pruned: 59
- Failed: 0
- Trials created: 127
- Trials reporting steps: 64
- Mean step: 22.25 / 45
- Step range: 9 to 45
- Best completed value: 4.44445e+06

## Diff-drive

### diff-drive mppi

- Finished trials: 126
- Complete: 1
- Pruned: 125
- Failed: 0
- Trials created: 190
- Trials reporting steps: 64
- Mean step: 19.39 / 45
- Step range: 9 to 45
- Best completed value: 244450

### diff-drive mppi_rl

- Finished trials: 0
- Complete: 0
- Pruned: 0
- Failed: 0
- Trials created: 0
- Trials reporting steps: 0
- Mean step: 0.00 / 45
- Step range: None to None
- Best completed value: none yet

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

- none yet

### Diff-drive

- none yet

## Car-like console

```
[mppi] tuning started
[mppi_rl] tuning: 10/100000 trials finished; best=no completed trial
[mppi_rl] tuning: 20/100000 trials finished; best=no completed trial
[mppi_rl] tuning: 30/100000 trials finished; best=7333335.403103587
[mppi] tuning: 10/100000 trials finished; best=6022227.41109235
[mppi_rl] tuning: 40/100000 trials finished; best=6888891.010052109
[mppi_rl] tuning: 50/100000 trials finished; best=6888891.010052109
[mppi_rl] tuning: 60/100000 trials finished; best=5111114.537889608
```

## Diff-drive console

```
[mppi] tuning: 50/100000 trials finished; best=no completed trial
[mppi] tuning: 60/100000 trials finished; best=no completed trial
[mppi] tuning: 70/100000 trials finished; best=no completed trial
[mppi] tuning: 80/100000 trials finished; best=no completed trial
[mppi] tuning: 90/100000 trials finished; best=no completed trial
[mppi] tuning: 100/100000 trials finished; best=no completed trial
[mppi] tuning: 110/100000 trials finished; best=no completed trial
[mppi] tuning: 120/100000 trials finished; best=no completed trial
```
