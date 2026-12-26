# Tuning progress

Updated: 2026-12-26 17:43:08 MSK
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

- Finished trials: 249
- Complete: 4
- Pruned: 245
- Failed: 0
- Trials created: 313
- Trials reporting steps: 64
- Mean step: 31.91 / 45
- Step range: 18 to 45
- Best completed value: 266674

### car-like mppi_rl

- Finished trials: 296
- Complete: 15
- Pruned: 281
- Failed: 0
- Trials created: 360
- Trials reporting steps: 64
- Mean step: 30.03 / 45
- Step range: 9 to 45
- Best completed value: 7.10432

## Diff-drive

### diff-drive mppi

- Finished trials: 385
- Complete: 7
- Pruned: 378
- Failed: 0
- Trials created: 449
- Trials reporting steps: 64
- Mean step: 30.31 / 45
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
[mppi_rl] tuning: 260/100000 trials finished; best=7.104322311416346
[mppi] tuning: 210/100000 trials finished; best=266673.6204811792
[mppi_rl] tuning: 270/100000 trials finished; best=7.104322311416346
[mppi] tuning: 220/100000 trials finished; best=266673.6204811792
[mppi_rl] tuning: 280/100000 trials finished; best=7.104322311416346
[mppi] tuning: 230/100000 trials finished; best=266673.6204811792
[mppi_rl] tuning: 290/100000 trials finished; best=7.104322311416346
[mppi] tuning: 240/100000 trials finished; best=266673.6204811792
```

## Diff-drive console

```
[mppi] tuning: 310/100000 trials finished; best=5.460045597466749
[mppi] tuning: 320/100000 trials finished; best=5.460045597466749
[mppi] tuning: 330/100000 trials finished; best=5.460045597466749
[mppi] tuning: 340/100000 trials finished; best=5.291813843440977
[mppi] tuning: 350/100000 trials finished; best=5.291813843440977
[mppi] tuning: 360/100000 trials finished; best=5.047427530528181
[mppi] tuning: 370/100000 trials finished; best=5.047427530528181
[mppi] tuning: 380/100000 trials finished; best=5.047427530528181
```
