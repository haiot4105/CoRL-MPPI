# Tuning progress

Updated: 2026-12-27 17:48:44 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 4
Diff-drive chunk: 2

## Settings

- Car-like: mppi and mppi_rl in parallel, n_jobs 64
- Diff-drive: mppi, mppi_rl, and mppi_n_step, one algorithm at a time
- Diff-drive n_jobs: 64, 32, and 64
- Both searches use 45 simulations per trial and 6-hour chunks
- Simulation threads: 4
- After each chunk: evaluate, zip results, push the archive to this branch

## Car-like

### car-like mppi

- Finished trials: 1644
- Complete: 14
- Pruned: 1630
- Failed: 0
- Trials created: 1708
- Trials reporting steps: 256
- Mean step: 28.91 / 45
- Step range: 6 to 45
- Best completed value: 10.755

### car-like mppi_rl

- Finished trials: 987
- Complete: 44
- Pruned: 943
- Failed: 0
- Trials created: 1051
- Trials reporting steps: 256
- Mean step: 38.88 / 45
- Step range: 15 to 45
- Best completed value: 5.91668

## Diff-drive

### diff-drive mppi

- Finished trials: 1116
- Complete: 14
- Pruned: 1102
- Failed: 0
- Trials created: 1116
- Trials reporting steps: 128
- Mean step: 40.87 / 45
- Step range: 23 to 45
- Best completed value: 5.04217

### diff-drive mppi_rl

- Finished trials: 286
- Complete: 11
- Pruned: 275
- Failed: 0
- Trials created: 318
- Trials reporting steps: 64
- Mean step: 42.73 / 45
- Step range: 35 to 45
- Best completed value: 3.30219

### diff-drive mppi_n_step

- Finished trials: 1248
- Complete: 15
- Pruned: 1233
- Failed: 0
- Trials created: 1248
- Trials reporting steps: 64
- Mean step: 37.14 / 45
- Step range: 18 to 45
- Best completed value: 5.90699

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `chunk-02-20261227-054328.tgz`
- `chunk-03-20261227-134451.tgz`
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `latest.tgz`

## Car-like console

```
[mppi] tuning: 430/100000 trials finished; best=10.755002627665485
[mppi_rl] tuning: 70/100000 trials finished; best=5.937336768497184
[mppi] tuning: 440/100000 trials finished; best=10.755002627665485
[mppi_rl] tuning: 80/100000 trials finished; best=5.937336768497184
[mppi] tuning: 450/100000 trials finished; best=10.755002627665485
[mppi_rl] tuning: 90/100000 trials finished; best=5.916680669864517
[mppi] tuning: 460/100000 trials finished; best=10.755002627665485
[mppi] tuning: 470/100000 trials finished; best=10.755002627665485
```

## Diff-drive console

```
[mppi] scenario 2/3: circle-layered-scenario-unc started
[mppi] scenario 2/3: circle-layered-scenario-unc finished
[mppi] scenario 3/3: corridor-diag-scenario-unc started
[mppi] scenario 3/3: corridor-diag-scenario-unc finished
[mppi] finished in 24687.6s; errors: 0
[mppi_rl] tuning: 10/100000 trials finished; best=3.3021867588386757
[mppi_rl] tuning: 20/100000 trials finished; best=3.3021867588386757
[mppi_rl] tuning: 30/100000 trials finished; best=3.3021867588386757
```
