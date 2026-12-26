# Tuning progress

Updated: 2026-12-26 14:27:25 MSK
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

- Finished trials: 10
- Complete: 1
- Pruned: 9
- Failed: 0
- Trials created: 74
- Trials reporting steps: 64
- Mean step: 19.52 / 45
- Step range: 9 to 45
- Best completed value: 6.02223e+06

### car-like mppi_rl

- Finished trials: 39
- Complete: 2
- Pruned: 37
- Failed: 0
- Trials created: 103
- Trials reporting steps: 64
- Mean step: 18.67 / 45
- Step range: 9 to 45
- Best completed value: 6.88889e+06

## Diff-drive

### diff-drive mppi

- Finished trials: 92
- Complete: 0
- Pruned: 92
- Failed: 0
- Trials created: 156
- Trials reporting steps: 64
- Mean step: 15.62 / 45
- Step range: 9 to 35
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
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-26-09-42-06
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-26-09-42-06
[mppi_rl] tuning started
[mppi] tuning started
[mppi_rl] tuning: 10/100000 trials finished; best=no completed trial
[mppi_rl] tuning: 20/100000 trials finished; best=no completed trial
[mppi_rl] tuning: 30/100000 trials finished; best=7333335.403103587
[mppi] tuning: 10/100000 trials finished; best=6022227.41109235
```

## Diff-drive console

```
[mppi] tuning: 20/100000 trials finished; best=no completed trial
[mppi] tuning: 30/100000 trials finished; best=no completed trial
[mppi] tuning: 40/100000 trials finished; best=no completed trial
[mppi] tuning: 50/100000 trials finished; best=no completed trial
[mppi] tuning: 60/100000 trials finished; best=no completed trial
[mppi] tuning: 70/100000 trials finished; best=no completed trial
[mppi] tuning: 80/100000 trials finished; best=no completed trial
[mppi] tuning: 90/100000 trials finished; best=no completed trial
```
