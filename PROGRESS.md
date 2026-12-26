# Tuning progress

Updated: 2026-12-26 19:58:38 MSK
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

- Finished trials: 387
- Complete: 6
- Pruned: 381
- Failed: 0
- Trials created: 387
- Trials reporting steps: 64
- Mean step: 34.53 / 45
- Step range: 18 to 45
- Best completed value: 44454.3

### car-like mppi_rl

- Finished trials: 410
- Complete: 21
- Pruned: 389
- Failed: 0
- Trials created: 419
- Trials reporting steps: 64
- Mean step: 36.64 / 45
- Step range: 15 to 45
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

- Finished trials: 15
- Complete: 0
- Pruned: 15
- Failed: 0
- Trials created: 47
- Trials reporting steps: 32
- Mean step: 8.88 / 45
- Step range: 7 to 15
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
[mppi] scenario 2/3: circle-layered-car-like-scenario-unc started
[mppi_rl] tuning: 390/100000 trials finished; best=7.008942123453042
[mppi_rl] tuning: 400/100000 trials finished; best=6.697906605034371
[mppi] scenario 2/3: circle-layered-car-like-scenario-unc finished
[mppi] scenario 3/3: corridor-diag-car-like-scenario-unc started
[mppi] scenario 3/3: corridor-diag-car-like-scenario-unc finished
[mppi] finished in 25629.8s; errors: 0
[mppi_rl] tuning: 410/100000 trials finished; best=6.584846354684287
```

## Diff-drive console

```
[mppi_rl] tuning started
[mppi] scenario 1/3: circle-scenario-unc finished
[mppi] scenario 2/3: circle-layered-scenario-unc started
[mppi_rl] tuning: 10/100000 trials finished; best=no completed trial
[mppi] scenario 2/3: circle-layered-scenario-unc finished
[mppi] scenario 3/3: corridor-diag-scenario-unc started
[mppi] scenario 3/3: corridor-diag-scenario-unc finished
[mppi] finished in 25102.8s; errors: 0
```
