# Tuning progress

Updated: 2026-12-29 02:12:50 MSK
Car-like status: finished, exit code 143
Diff-drive status: between chunks or not running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 7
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

- Finished trials: 3839
- Complete: 17
- Pruned: 3822
- Failed: 0
- Trials created: 3903
- Trials reporting steps: 448
- Mean step: 25.33 / 45
- Step range: 5 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1544
- Complete: 63
- Pruned: 1481
- Failed: 0
- Trials created: 1608
- Trials reporting steps: 448
- Mean step: 37.51 / 45
- Step range: 7 to 45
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

- Finished trials: 765
- Complete: 110
- Pruned: 655
- Failed: 0
- Trials created: 765
- Trials reporting steps: 96
- Mean step: 44.29 / 45
- Step range: 36 to 45
- Best completed value: 3.01151

### diff-drive mppi_n_step

- Finished trials: 3967
- Complete: 24
- Pruned: 3943
- Failed: 0
- Trials created: 3967
- Trials reporting steps: 192
- Mean step: 36.33 / 45
- Step range: 15 to 45
- Best completed value: 5.57566

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `chunk-02-20261227-054328.tgz`
- `chunk-03-20261227-134451.tgz`
- `chunk-04-20261227-221021.tgz`
- `chunk-05-20261228-063354.tgz`
- `chunk-06-20261228-145522.tgz`
- `chunk-07-20261228-161815.tgz`
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `chunk-02-20261228-060818.tgz`
- `chunk-03-20261229-021249.tgz`
- `latest.tgz`

## Car-like console

```
[mppi] tuning: 140/100000 trials finished; best=10.542678023301546
[mppi] tuning: 150/100000 trials finished; best=10.542678023301546
[mppi] tuning: 160/100000 trials finished; best=10.542678023301546
[mppi] tuning: 170/100000 trials finished; best=10.542678023301546
[mppi_rl] tuning: 30/100000 trials finished; best=5.869980879836595
[mppi] tuning: 180/100000 trials finished; best=10.542678023301546
[mppi] tuning: 190/100000 trials finished; best=10.542678023301546
2026-12-28 16:18:04 chunk 7 pipeline exit 143
```

## Diff-drive console

```
[mppi_n_step] scenario 2/3: circle-layered-scenario-unc finished
[mppi_n_step] scenario 3/3: corridor-diag-scenario-unc started
[mppi_n_step] scenario 3/3: corridor-diag-scenario-unc finished
[mppi_n_step] finished in 25797.8s; errors: 0
Pipeline finished in 72264.8s; errors: 0
2026-12-29 02:12:49 chunk 3 pipeline exit 0
/home/skrynnik/experiments/car-like-tuning/progress-repo/archives/diff-drive-search2/chunk-03-20261229-021249.tgz
size 3452120
```
