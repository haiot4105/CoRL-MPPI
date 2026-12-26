# Tuning progress

Updated: 2026-12-26 13:57:19 MSK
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

- Finished trials: 4
- Complete: 0
- Pruned: 4
- Failed: 0
- Trials created: 68
- Trials reporting steps: 64
- Mean step: 14.09 / 45
- Step range: 9 to 34
- Best completed value: none yet

### car-like mppi_rl

- Finished trials: 25
- Complete: 0
- Pruned: 25
- Failed: 0
- Trials created: 89
- Trials reporting steps: 64
- Mean step: 15.14 / 45
- Step range: 8 to 43
- Best completed value: none yet

## Diff-drive

### diff-drive mppi

- Finished trials: 63
- Complete: 0
- Pruned: 63
- Failed: 0
- Trials created: 127
- Trials reporting steps: 64
- Mean step: 9.39 / 45
- Step range: 9 to 23
- Best completed value: none yet

### diff-drive mppi_rl

- Finished trials: 0
- Complete: 0
- Pruned: 0
- Failed: 0
- Trials created: 0
- Trials reporting steps: 0
- Mean step: 0.00 / 45
- Step range: None to None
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
2026-12-26 12:42:06 starting chunk 1 timeout 21600s
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-26-09-42-06
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-26-09-42-06
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-26-09-42-06
[mppi_rl] tuning started
[mppi] tuning started
[mppi_rl] tuning: 10/100000 trials finished; best=no completed trial
[mppi_rl] tuning: 20/100000 trials finished; best=no completed trial
```

## Diff-drive console

```
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-diff-drive-2026-12-26-10-00-10
[mppi] tuning started
[mppi] tuning: 10/100000 trials finished; best=no completed trial
[mppi] tuning: 20/100000 trials finished; best=no completed trial
[mppi] tuning: 30/100000 trials finished; best=no completed trial
[mppi] tuning: 40/100000 trials finished; best=no completed trial
[mppi] tuning: 50/100000 trials finished; best=no completed trial
[mppi] tuning: 60/100000 trials finished; best=no completed trial
```
