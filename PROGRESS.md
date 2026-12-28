# Tuning progress

Updated: 2026-12-28 14:55:23 MSK
Car-like status: between chunks or not running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 6
Diff-drive chunk: 3

## Settings

- Car-like: mppi and mppi_rl in parallel, n_jobs 64
- Diff-drive: mppi, mppi_rl, and mppi_n_step, one algorithm at a time
- Diff-drive n_jobs: 64, 32, and 64
- Both searches use 45 simulations per trial and 6-hour chunks
- Simulation threads: 4
- After each chunk: evaluate, zip results, push the archive to this branch

## Car-like

### car-like mppi

- Finished trials: 3649
- Complete: 17
- Pruned: 3632
- Failed: 0
- Trials created: 3649
- Trials reporting steps: 384
- Mean step: 27.94 / 45
- Step range: 6 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1512
- Complete: 63
- Pruned: 1449
- Failed: 0
- Trials created: 1512
- Trials reporting steps: 384
- Mean step: 41.02 / 45
- Step range: 15 to 45
- Best completed value: 5.86998

## Diff-drive

### diff-drive mppi

- Finished trials: 1990
- Complete: 18
- Pruned: 1972
- Failed: 0
- Trials created: 1990
- Trials reporting steps: 192
- Mean step: 41.43 / 45
- Step range: 23 to 45
- Best completed value: 5.04217

### diff-drive mppi_rl

- Finished trials: 579
- Complete: 56
- Pruned: 523
- Failed: 0
- Trials created: 611
- Trials reporting steps: 96
- Mean step: 44.05 / 45
- Step range: 36 to 45
- Best completed value: 3.065

### diff-drive mppi_n_step

- Finished trials: 2422
- Complete: 21
- Pruned: 2401
- Failed: 0
- Trials created: 2422
- Trials reporting steps: 128
- Mean step: 36.56 / 45
- Step range: 18 to 45
- Best completed value: 5.62755

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `chunk-02-20261227-054328.tgz`
- `chunk-03-20261227-134451.tgz`
- `chunk-04-20261227-221021.tgz`
- `chunk-05-20261228-063354.tgz`
- `chunk-06-20261228-145522.tgz`
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `chunk-02-20261228-060818.tgz`
- `latest.tgz`

## Car-like console

```
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc finished
[mppi_rl] scenario 3/3: corridor-diag-car-like-scenario-unc started
[mppi_rl] scenario 3/3: corridor-diag-car-like-scenario-unc finished
[mppi_rl] finished in 30074.6s; errors: 0
Pipeline finished in 30082.8s; errors: 0
2026-12-28 14:55:22 chunk 6 pipeline exit 0
/home/skrynnik/experiments/car-like-tuning/progress-repo/archives/search2/chunk-06-20261228-145522.tgz
size 2532815
```

## Diff-drive console

```
[mppi_rl] tuning: 10/100000 trials finished; best=3.0802361721730342
[mppi_rl] tuning: 20/100000 trials finished; best=3.0802361721730342
[mppi_rl] tuning: 30/100000 trials finished; best=3.0802361721730342
[mppi_rl] tuning: 40/100000 trials finished; best=3.0802361721730342
[mppi_rl] tuning: 50/100000 trials finished; best=3.064999530189088
[mppi_rl] tuning: 60/100000 trials finished; best=3.064999530189088
[mppi_rl] tuning: 70/100000 trials finished; best=3.064999530189088
[mppi_rl] tuning: 80/100000 trials finished; best=3.064999530189088
```
