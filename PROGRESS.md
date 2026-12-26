# Tuning progress

Updated: 2026-12-26 15:42:41 MSK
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

- Finished trials: 82
- Complete: 3
- Pruned: 79
- Failed: 0
- Trials created: 146
- Trials reporting steps: 64
- Mean step: 31.23 / 45
- Step range: 18 to 45
- Best completed value: 288899

### car-like mppi_rl

- Finished trials: 97
- Complete: 8
- Pruned: 89
- Failed: 0
- Trials created: 161
- Trials reporting steps: 64
- Mean step: 26.83 / 45
- Step range: 9 to 45
- Best completed value: 888896

## Diff-drive

### diff-drive mppi

- Finished trials: 220
- Complete: 3
- Pruned: 217
- Failed: 0
- Trials created: 284
- Trials reporting steps: 64
- Mean step: 22.86 / 45
- Step range: 15 to 45
- Best completed value: 6.48116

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
[mppi_rl] tuning: 90/100000 trials finished; best=888895.8301094032
[mppi] tuning: 20/100000 trials finished; best=288898.9275265177
[mppi] tuning: 30/100000 trials finished; best=288898.9275265177
[mppi] tuning: 40/100000 trials finished; best=288898.9275265177
[mppi] tuning: 50/100000 trials finished; best=288898.9275265177
[mppi] tuning: 60/100000 trials finished; best=288898.9275265177
[mppi] tuning: 70/100000 trials finished; best=288898.9275265177
[mppi] tuning: 80/100000 trials finished; best=288898.9275265177
```

## Diff-drive console

```
[mppi] tuning: 150/100000 trials finished; best=22227.50940137956
[mppi] tuning: 160/100000 trials finished; best=22227.50940137956
[mppi] tuning: 170/100000 trials finished; best=22227.50940137956
[mppi] tuning: 180/100000 trials finished; best=6.481164812465532
[mppi] tuning: 190/100000 trials finished; best=6.481164812465532
[mppi] tuning: 200/100000 trials finished; best=6.481164812465532
[mppi] tuning: 210/100000 trials finished; best=6.481164812465532
[mppi] tuning: 220/100000 trials finished; best=6.481164812465532
```
