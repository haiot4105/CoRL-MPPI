# Tuning progress

Updated: 2026-12-26 16:27:51 MSK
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

- Finished trials: 157
- Complete: 4
- Pruned: 153
- Failed: 0
- Trials created: 221
- Trials reporting steps: 64
- Mean step: 31.44 / 45
- Step range: 18 to 45
- Best completed value: 266674

### car-like mppi_rl

- Finished trials: 204
- Complete: 15
- Pruned: 189
- Failed: 0
- Trials created: 268
- Trials reporting steps: 64
- Mean step: 28.67 / 45
- Step range: 9 to 45
- Best completed value: 7.10432

## Diff-drive

### diff-drive mppi

- Finished trials: 286
- Complete: 5
- Pruned: 281
- Failed: 0
- Trials created: 350
- Trials reporting steps: 64
- Mean step: 25.02 / 45
- Step range: 15 to 45
- Best completed value: 5.46005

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
[mppi_rl] tuning: 150/100000 trials finished; best=7.104322311416346
[mppi_rl] tuning: 160/100000 trials finished; best=7.104322311416346
[mppi] tuning: 140/100000 trials finished; best=266673.6204811792
[mppi_rl] tuning: 170/100000 trials finished; best=7.104322311416346
[mppi_rl] tuning: 180/100000 trials finished; best=7.104322311416346
[mppi_rl] tuning: 190/100000 trials finished; best=7.104322311416346
[mppi] tuning: 150/100000 trials finished; best=266673.6204811792
[mppi_rl] tuning: 200/100000 trials finished; best=7.104322311416346
```

## Diff-drive console

```
[mppi] tuning: 210/100000 trials finished; best=6.481164812465532
[mppi] tuning: 220/100000 trials finished; best=6.481164812465532
[mppi] tuning: 230/100000 trials finished; best=6.481164812465532
[mppi] tuning: 240/100000 trials finished; best=6.481164812465532
[mppi] tuning: 250/100000 trials finished; best=6.481164812465532
[mppi] tuning: 260/100000 trials finished; best=6.481164812465532
[mppi] tuning: 270/100000 trials finished; best=5.880835279175881
[mppi] tuning: 280/100000 trials finished; best=5.460045597466749
```
