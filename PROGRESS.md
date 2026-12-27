# Tuning progress

Updated: 2026-12-27 09:44:52 MSK
Car-like status: running
Diff-drive status: between chunks or not running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 3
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

- Finished trials: 957
- Complete: 11
- Pruned: 946
- Failed: 0
- Trials created: 1021
- Trials reporting steps: 192
- Mean step: 30.53 / 45
- Step range: 14 to 45
- Best completed value: 22232.4

### car-like mppi_rl

- Finished trials: 786
- Complete: 33
- Pruned: 753
- Failed: 0
- Trials created: 850
- Trials reporting steps: 192
- Mean step: 37.83 / 45
- Step range: 13 to 45
- Best completed value: 6.14848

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
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `latest.tgz`

## Car-like console

```
[mppi_rl] tuning: 100/100000 trials finished; best=6.148475051289788
[mppi_rl] tuning: 110/100000 trials finished; best=6.148475051289788
[mppi] tuning: 190/100000 trials finished; best=22232.418955262732
[mppi] tuning: 200/100000 trials finished; best=22232.418955262732
[mppi_rl] tuning: 120/100000 trials finished; best=6.148475051289788
[mppi] tuning: 210/100000 trials finished; best=22232.418955262732
[mppi] tuning: 220/100000 trials finished; best=22232.418955262732
[mppi] tuning: 230/100000 trials finished; best=22232.418955262732
```

## Diff-drive console

```
[mppi_n_step] scenario 2/3: circle-layered-scenario-unc finished
[mppi_n_step] scenario 3/3: corridor-diag-scenario-unc started
[mppi_n_step] scenario 3/3: corridor-diag-scenario-unc finished
[mppi_n_step] finished in 25978.7s; errors: 0
Pipeline finished in 74681.8s; errors: 0
2026-12-27 09:44:52 chunk 1 pipeline exit 0
/home/skrynnik/experiments/car-like-tuning/progress-repo/archives/diff-drive-search2/chunk-01-20261227-094452.tgz
size 1022244
```
