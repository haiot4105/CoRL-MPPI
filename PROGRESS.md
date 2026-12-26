# Tuning progress

Updated: 2026-12-26 22:29:12 MSK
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

- Finished trials: 414
- Complete: 6
- Pruned: 408
- Failed: 0
- Trials created: 478
- Trials reporting steps: 128
- Mean step: 22.80 / 45
- Step range: 6 to 45
- Best completed value: 44454.3

### car-like mppi_rl

- Finished trials: 449
- Complete: 21
- Pruned: 428
- Failed: 0
- Trials created: 513
- Trials reporting steps: 128
- Mean step: 23.53 / 45
- Step range: 5 to 45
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

- Finished trials: 143
- Complete: 4
- Pruned: 139
- Failed: 0
- Trials created: 175
- Trials reporting steps: 32
- Mean step: 38.41 / 45
- Step range: 25 to 45
- Best completed value: 3.32372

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

- `chunk-01-20261226-212304.tgz`
- `latest.tgz`

### Diff-drive

- none yet

## Car-like console

```
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-26-18-23-08
[mppi_rl] tuning started
[mppi] tuning started
[mppi_rl] tuning: 10/100000 trials finished; best=6.584846354684287
[mppi] tuning: 10/100000 trials finished; best=44454.3440550314
[mppi_rl] tuning: 20/100000 trials finished; best=6.584846354684287
[mppi] tuning: 20/100000 trials finished; best=44454.3440550314
[mppi_rl] tuning: 30/100000 trials finished; best=6.584846354684287
```

## Diff-drive console

```
[mppi_rl] tuning: 70/100000 trials finished; best=3.930348033725175
[mppi_rl] tuning: 80/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 90/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 100/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 110/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 120/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 130/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 140/100000 trials finished; best=3.3237214141122347
```
