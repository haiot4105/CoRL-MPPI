# Tuning progress

Updated: 2026-12-26 15:57:45 MSK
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

- Finished trials: 110
- Complete: 4
- Pruned: 106
- Failed: 0
- Trials created: 174
- Trials reporting steps: 64
- Mean step: 31.34 / 45
- Step range: 18 to 45
- Best completed value: 266674

### car-like mppi_rl

- Finished trials: 115
- Complete: 11
- Pruned: 104
- Failed: 0
- Trials created: 179
- Trials reporting steps: 64
- Mean step: 28.00 / 45
- Step range: 9 to 45
- Best completed value: 222228

## Diff-drive

### diff-drive mppi

- Finished trials: 246
- Complete: 3
- Pruned: 243
- Failed: 0
- Trials created: 310
- Trials reporting steps: 64
- Mean step: 23.31 / 45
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
[mppi] tuning: 60/100000 trials finished; best=288898.9275265177
[mppi] tuning: 70/100000 trials finished; best=288898.9275265177
[mppi] tuning: 80/100000 trials finished; best=288898.9275265177
[mppi_rl] tuning: 100/100000 trials finished; best=888895.8301094032
[mppi] tuning: 90/100000 trials finished; best=288898.9275265177
[mppi_rl] tuning: 110/100000 trials finished; best=222228.4478975909
[mppi] tuning: 100/100000 trials finished; best=266673.6204811792
[mppi] tuning: 110/100000 trials finished; best=266673.6204811792
```

## Diff-drive console

```
[mppi] tuning: 170/100000 trials finished; best=22227.50940137956
[mppi] tuning: 180/100000 trials finished; best=6.481164812465532
[mppi] tuning: 190/100000 trials finished; best=6.481164812465532
[mppi] tuning: 200/100000 trials finished; best=6.481164812465532
[mppi] tuning: 210/100000 trials finished; best=6.481164812465532
[mppi] tuning: 220/100000 trials finished; best=6.481164812465532
[mppi] tuning: 230/100000 trials finished; best=6.481164812465532
[mppi] tuning: 240/100000 trials finished; best=6.481164812465532
```
