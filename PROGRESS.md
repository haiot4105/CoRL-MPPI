# Tuning progress

Updated: 2026-12-27 03:45:27 MSK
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

- Finished trials: 692
- Complete: 8
- Pruned: 684
- Failed: 0
- Trials created: 724
- Trials reporting steps: 128
- Mean step: 32.00 / 45
- Step range: 15 to 45
- Best completed value: 44454.3

### car-like mppi_rl

- Finished trials: 607
- Complete: 26
- Pruned: 581
- Failed: 0
- Trials created: 657
- Trials reporting steps: 128
- Mean step: 37.03 / 45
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

- Finished trials: 248
- Complete: 7
- Pruned: 241
- Failed: 0
- Trials created: 248
- Trials reporting steps: 32
- Mean step: 43.28 / 45
- Step range: 36 to 45
- Best completed value: 3.30219

### diff-drive mppi_n_step

- Finished trials: 31
- Complete: 5
- Pruned: 26
- Failed: 0
- Trials created: 95
- Trials reporting steps: 64
- Mean step: 25.00 / 45
- Step range: 9 to 45
- Best completed value: 4e+06

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `latest.tgz`

### Diff-drive

- none yet

## Car-like console

```
[mppi] tuning: 250/100000 trials finished; best=44454.3440550314
[mppi] tuning: 260/100000 trials finished; best=44454.3440550314
[mppi_rl] tuning: 170/100000 trials finished; best=6.295255810339798
[mppi] tuning: 270/100000 trials finished; best=44454.3440550314
[mppi] tuning: 280/100000 trials finished; best=44454.3440550314
[mppi_rl] tuning: 180/100000 trials finished; best=6.295255810339798
[mppi] tuning: 290/100000 trials finished; best=44454.3440550314
[mppi] tuning: 300/100000 trials finished; best=44454.3440550314
```

## Diff-drive console

```
[mppi_rl] scenario 2/3: circle-layered-scenario-unc started
[mppi_rl] scenario 2/3: circle-layered-scenario-unc finished
[mppi_rl] scenario 3/3: corridor-diag-scenario-unc started
[mppi_n_step] tuning: 10/100000 trials finished; best=7133335.776312543
[mppi_rl] scenario 3/3: corridor-diag-scenario-unc finished
[mppi_rl] finished in 28492.0s; errors: 0
[mppi_n_step] tuning: 20/100000 trials finished; best=5111114.519753802
[mppi_n_step] tuning: 30/100000 trials finished; best=4000004.9244438782
```
