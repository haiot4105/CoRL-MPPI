# Tuning progress

Updated: 2026-12-27 22:34:59 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 5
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

- Finished trials: 1933
- Complete: 17
- Pruned: 1916
- Failed: 0
- Trials created: 1997
- Trials reporting steps: 320
- Mean step: 25.46 / 45
- Step range: 3 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1101
- Complete: 46
- Pruned: 1055
- Failed: 0
- Trials created: 1165
- Trials reporting steps: 320
- Mean step: 33.31 / 45
- Step range: 4 to 45
- Best completed value: 5.91668

## Diff-drive

### diff-drive mppi

- Finished trials: 1116
- Complete: 14
- Pruned: 1102
- Failed: 0
- Trials created: 1116
- Trials reporting steps: 128
- Mean step: 40.87 / 45
- Step range: 23 to 45
- Best completed value: 5.04217

### diff-drive mppi_rl

- Finished trials: 476
- Complete: 37
- Pruned: 439
- Failed: 0
- Trials created: 496
- Trials reporting steps: 64
- Mean step: 43.92 / 45
- Step range: 36 to 45
- Best completed value: 3.13209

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
- `chunk-04-20261227-221021.tgz`
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `latest.tgz`

## Car-like console

```
2026-12-27 22:10:26 starting chunk 5 timeout 21600s
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-27-19-10-26
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-27-19-10-26
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-27-19-10-26
[mppi_rl] tuning started
[mppi] tuning started
[mppi] tuning: 10/100000 trials finished; best=10.542678023301546
[mppi] tuning: 20/100000 trials finished; best=10.542678023301546
```

## Diff-drive console

```
[mppi_rl] tuning: 150/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 160/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 170/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 180/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 190/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 200/100000 trials finished; best=3.143279398063525
[mppi_rl] tuning: 210/100000 trials finished; best=3.13506580621291
[mppi_rl] tuning: 220/100000 trials finished; best=3.13506580621291
```
