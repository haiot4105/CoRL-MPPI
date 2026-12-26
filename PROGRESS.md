# Tuning progress

Updated: 2026-12-26 18:43:22 MSK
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

- Finished trials: 325
- Complete: 6
- Pruned: 319
- Failed: 0
- Trials created: 387
- Trials reporting steps: 64
- Mean step: 33.97 / 45
- Step range: 18 to 45
- Best completed value: 44454.3

### car-like mppi_rl

- Finished trials: 356
- Complete: 15
- Pruned: 341
- Failed: 0
- Trials created: 419
- Trials reporting steps: 64
- Mean step: 32.08 / 45
- Step range: 9 to 45
- Best completed value: 7.10432

## Diff-drive

### diff-drive mppi

- Finished trials: 451
- Complete: 7
- Pruned: 444
- Failed: 0
- Trials created: 515
- Trials reporting steps: 64
- Mean step: 34.44 / 45
- Step range: 18 to 45
- Best completed value: 5.04743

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
[mppi_rl] tuning: 330/100000 trials finished; best=7.104322311416346
[mppi] tuning: 280/100000 trials finished; best=266673.6204811792
[mppi] tuning: 290/100000 trials finished; best=111120.49050935965
[mppi] tuning: 300/100000 trials finished; best=111120.49050935965
[mppi_rl] tuning: 340/100000 trials finished; best=7.104322311416346
[mppi] tuning: 310/100000 trials finished; best=111120.49050935965
[mppi_rl] tuning: 350/100000 trials finished; best=7.104322311416346
[mppi] tuning: 320/100000 trials finished; best=44454.3440550314
```

## Diff-drive console

```
[mppi] tuning: 380/100000 trials finished; best=5.047427530528181
[mppi] tuning: 390/100000 trials finished; best=5.047427530528181
[mppi] tuning: 400/100000 trials finished; best=5.047427530528181
[mppi] tuning: 410/100000 trials finished; best=5.047427530528181
[mppi] tuning: 420/100000 trials finished; best=5.047427530528181
[mppi] tuning: 430/100000 trials finished; best=5.047427530528181
[mppi] tuning: 440/100000 trials finished; best=5.047427530528181
[mppi] tuning: 450/100000 trials finished; best=5.047427530528181
```
