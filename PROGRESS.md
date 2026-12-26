# Tuning progress

Updated: 2026-12-26 13:27:12 MSK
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

- Finished trials: 2
- Complete: 0
- Pruned: 2
- Failed: 0
- Trials created: 66
- Trials reporting steps: 64
- Mean step: 8.31 / 45
- Step range: 6 to 24
- Best completed value: none yet

### car-like mppi_rl

- Finished trials: 5
- Complete: 0
- Pruned: 5
- Failed: 0
- Trials created: 69
- Trials reporting steps: 64
- Mean step: 9.91 / 45
- Step range: 5 to 28
- Best completed value: none yet

## Diff-drive

### diff-drive mppi

- Finished trials: 3
- Complete: 0
- Pruned: 3
- Failed: 0
- Trials created: 67
- Trials reporting steps: 64
- Mean step: 6.84 / 45
- Step range: 6 to 11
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
car_like_mppi_orca.yaml timeout 21600
car_like_mppi_rl.yaml timeout 21600
2026-12-26 12:42:06 starting chunk 1 timeout 21600s
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-26-09-42-06
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-26-09-42-06
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-26-09-42-06
[mppi_rl] tuning started
[mppi] tuning started
```

## Diff-drive console

```
mppi_orca.yaml timeout 21600
mppi_rl.yaml timeout 21600
mppi_n_step.yaml timeout 21600
2026-12-26 13:00:09 starting chunk 1 timeout 21600s
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-diff-drive-2026-12-26-10-00-10
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-diff-drive-2026-12-26-10-00-10
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-diff-drive-2026-12-26-10-00-10
[mppi] tuning started
```
