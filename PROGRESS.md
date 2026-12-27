# Tuning progress

Updated: 2026-12-27 05:43:28 MSK
Car-like status: between chunks or not running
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

- Finished trials: 724
- Complete: 10
- Pruned: 714
- Failed: 0
- Trials created: 724
- Trials reporting steps: 128
- Mean step: 33.04 / 45
- Step range: 15 to 45
- Best completed value: 22232.5

### car-like mppi_rl

- Finished trials: 657
- Complete: 28
- Pruned: 629
- Failed: 0
- Trials created: 657
- Trials reporting steps: 128
- Mean step: 38.56 / 45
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

- Finished trials: 495
- Complete: 12
- Pruned: 483
- Failed: 0
- Trials created: 559
- Trials reporting steps: 64
- Mean step: 33.34 / 45
- Step range: 17 to 45
- Best completed value: 44450.5

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `chunk-02-20261227-054328.tgz`
- `latest.tgz`

### Diff-drive

- none yet

## Car-like console

```
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc finished
[mppi_rl] scenario 3/3: corridor-diag-car-like-scenario-unc started
[mppi_rl] scenario 3/3: corridor-diag-car-like-scenario-unc finished
[mppi_rl] finished in 30013.4s; errors: 0
Pipeline finished in 30020.2s; errors: 0
2026-12-27 05:43:28 chunk 2 pipeline exit 0
/home/skrynnik/experiments/car-like-tuning/progress-repo/archives/search2/chunk-02-20261227-054328.tgz
size 744066
```

## Diff-drive console

```
[mppi_n_step] tuning: 420/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 430/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 440/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 450/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 460/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 470/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 480/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 490/100000 trials finished; best=44450.509224452486
```
