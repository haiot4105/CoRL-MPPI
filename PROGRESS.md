# Tuning progress

Updated: 2026-12-27 14:02:49 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 4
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

- Finished trials: 1194
- Complete: 13
- Pruned: 1181
- Failed: 0
- Trials created: 1258
- Trials reporting steps: 256
- Mean step: 25.24 / 45
- Step range: 2 to 45
- Best completed value: 11.0495

### car-like mppi_rl

- Finished trials: 899
- Complete: 40
- Pruned: 859
- Failed: 0
- Trials created: 963
- Trials reporting steps: 256
- Mean step: 30.97 / 45
- Step range: 3 to 45
- Best completed value: 5.93734

## Diff-drive

### diff-drive mppi

- Finished trials: 886
- Complete: 11
- Pruned: 875
- Failed: 0
- Trials created: 950
- Trials reporting steps: 128
- Mean step: 40.28 / 45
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
- `chunk-03-20261227-134451.tgz`
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `latest.tgz`

## Car-like console

```
2026-12-27 13:44:56 starting chunk 4 timeout 21600s
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-27-10-44-57
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-27-10-44-57
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-27-10-44-57
[mppi] tuning started
[mppi_rl] tuning started
[mppi] tuning: 10/100000 trials finished; best=11.04946805871535
[mppi] tuning: 20/100000 trials finished; best=11.04946805871535
```

## Diff-drive console

```
[mppi] tuning: 280/100000 trials finished; best=5.047427530528181
[mppi] tuning: 290/100000 trials finished; best=5.047427530528181
[mppi] tuning: 300/100000 trials finished; best=5.047427530528181
[mppi] tuning: 310/100000 trials finished; best=5.047427530528181
[mppi] tuning: 320/100000 trials finished; best=5.047427530528181
[mppi] tuning: 330/100000 trials finished; best=5.047427530528181
[mppi] tuning: 340/100000 trials finished; best=5.047427530528181
[mppi] tuning: 350/100000 trials finished; best=5.047427530528181
```
