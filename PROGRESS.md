# Tuning progress

Updated: 2026-12-28 06:37:06 MSK
Car-like status: running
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

- Finished trials: 2735
- Complete: 17
- Pruned: 2718
- Failed: 0
- Trials created: 2799
- Trials reporting steps: 384
- Mean step: 24.52 / 45
- Step range: 1 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1310
- Complete: 54
- Pruned: 1256
- Failed: 0
- Trials created: 1374
- Trials reporting steps: 384
- Mean step: 34.12 / 45
- Step range: 1 to 45
- Best completed value: 5.91236

## Diff-drive

### diff-drive mppi

- Finished trials: 1165
- Complete: 14
- Pruned: 1151
- Failed: 0
- Trials created: 1229
- Trials reporting steps: 192
- Mean step: 30.97 / 45
- Step range: 6 to 45
- Best completed value: 5.04217

### diff-drive mppi_rl

- Finished trials: 496
- Complete: 42
- Pruned: 454
- Failed: 0
- Trials created: 496
- Trials reporting steps: 64
- Mean step: 43.98 / 45
- Step range: 36 to 45
- Best completed value: 3.08024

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
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `chunk-02-20261228-060818.tgz`
- `latest.tgz`

## Car-like console

```
car_like_mppi_orca.yaml timeout 21600
car_like_mppi_rl.yaml timeout 21600
2026-12-28 06:33:59 starting chunk 6 timeout 21600s
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-28-03-33-59
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-28-03-33-59
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-28-03-33-59
[mppi] tuning started
[mppi_rl] tuning started
```

## Diff-drive console

```
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-diff-drive-2026-12-28-03-08-24
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-diff-drive-2026-12-28-03-08-24
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-diff-drive-2026-12-28-03-08-24
[mppi] tuning started
[mppi] tuning: 10/100000 trials finished; best=5.042174951012285
[mppi] tuning: 20/100000 trials finished; best=5.042174951012285
[mppi] tuning: 30/100000 trials finished; best=5.042174951012285
[mppi] tuning: 40/100000 trials finished; best=5.042174951012285
```
