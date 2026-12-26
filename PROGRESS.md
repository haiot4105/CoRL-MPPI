# Tuning progress

Updated: 2026-12-26 21:59:05 MSK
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

- Finished trials: 396
- Complete: 6
- Pruned: 390
- Failed: 0
- Trials created: 460
- Trials reporting steps: 128
- Mean step: 20.25 / 45
- Step range: 5 to 45
- Best completed value: 44454.3

### car-like mppi_rl

- Finished trials: 438
- Complete: 21
- Pruned: 417
- Failed: 0
- Trials created: 502
- Trials reporting steps: 128
- Mean step: 21.32 / 45
- Step range: 3 to 45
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

- Finished trials: 133
- Complete: 4
- Pruned: 129
- Failed: 0
- Trials created: 165
- Trials reporting steps: 32
- Mean step: 36.97 / 45
- Step range: 18 to 45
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
car_like_mppi_rl.yaml timeout 21600
2026-12-26 21:23:08 starting chunk 2 timeout 21600s
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-26-18-23-08
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-26-18-23-08
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-26-18-23-08
[mppi_rl] tuning started
[mppi] tuning started
[mppi_rl] tuning: 10/100000 trials finished; best=6.584846354684287
```

## Diff-drive console

```
[mppi_rl] tuning: 60/100000 trials finished; best=no completed trial
[mppi_rl] tuning: 70/100000 trials finished; best=3.930348033725175
[mppi_rl] tuning: 80/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 90/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 100/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 110/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 120/100000 trials finished; best=3.3237214141122347
[mppi_rl] tuning: 130/100000 trials finished; best=3.3237214141122347
```
