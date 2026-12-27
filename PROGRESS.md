# Tuning progress

Updated: 2026-12-27 10:32:01 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 3
Diff-drive chunk: 2

## Settings

- Car-like: mppi and mppi_rl in parallel, n_jobs 64
- Diff-drive: mppi, mppi_rl, and mppi_n_step, one algorithm at a time
- Diff-drive n_jobs: 64, 32, and 64
- Both searches use 45 simulations per trial and 6-hour chunks
- Simulation threads: 4
- After each chunk: evaluate, zip results, push the archive to this branch

## Car-like

### car-like mppi

- Finished trials: 1015
- Complete: 12
- Pruned: 1003
- Failed: 0
- Trials created: 1079
- Trials reporting steps: 192
- Mean step: 31.08 / 45
- Step range: 14 to 45
- Best completed value: 22232.3

### car-like mppi_rl

- Finished trials: 800
- Complete: 33
- Pruned: 767
- Failed: 0
- Trials created: 864
- Trials reporting steps: 192
- Mean step: 38.47 / 45
- Step range: 15 to 45
- Best completed value: 6.14848

## Diff-drive

### diff-drive mppi

- Finished trials: 575
- Complete: 8
- Pruned: 567
- Failed: 0
- Trials created: 639
- Trials reporting steps: 128
- Mean step: 29.20 / 45
- Step range: 9 to 45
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
[mppi_rl] tuning: 130/100000 trials finished; best=6.148475051289788
[mppi] tuning: 240/100000 trials finished; best=22232.418955262732
[mppi] tuning: 250/100000 trials finished; best=22232.418955262732
[mppi] tuning: 260/100000 trials finished; best=22232.418955262732
[mppi_rl] tuning: 140/100000 trials finished; best=6.148475051289788
[mppi] tuning: 270/100000 trials finished; best=22232.418955262732
[mppi] tuning: 280/100000 trials finished; best=22232.26771561629
[mppi] tuning: 290/100000 trials finished; best=22232.26771561629
```

## Diff-drive console

```
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-diff-drive-2026-12-27-06-44-56
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-diff-drive-2026-12-27-06-44-56
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-diff-drive-2026-12-27-06-44-56
[mppi] tuning started
[mppi] tuning: 10/100000 trials finished; best=5.047427530528181
[mppi] tuning: 20/100000 trials finished; best=5.047427530528181
[mppi] tuning: 30/100000 trials finished; best=5.047427530528181
[mppi] tuning: 40/100000 trials finished; best=5.047427530528181
```
