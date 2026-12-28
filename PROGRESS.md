# Tuning progress

Updated: 2026-12-28 15:09:22 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 7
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

- Finished trials: 3670
- Complete: 17
- Pruned: 3653
- Failed: 0
- Trials created: 3734
- Trials reporting steps: 448
- Mean step: 24.46 / 45
- Step range: 2 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1515
- Complete: 63
- Pruned: 1452
- Failed: 0
- Trials created: 1579
- Trials reporting steps: 448
- Mean step: 35.68 / 45
- Step range: 2 to 45
- Best completed value: 5.86998

## Diff-drive

### diff-drive mppi

- Finished trials: 1990
- Complete: 18
- Pruned: 1972
- Failed: 0
- Trials created: 1990
- Trials reporting steps: 192
- Mean step: 41.43 / 45
- Step range: 23 to 45
- Best completed value: 5.04217

### diff-drive mppi_rl

- Finished trials: 595
- Complete: 62
- Pruned: 533
- Failed: 0
- Trials created: 627
- Trials reporting steps: 96
- Mean step: 44.09 / 45
- Step range: 36 to 45
- Best completed value: 3.03724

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
- `chunk-06-20261228-145522.tgz`
- `latest.tgz`

### Diff-drive

- `chunk-01-20261227-094452.tgz`
- `chunk-02-20261228-060818.tgz`
- `latest.tgz`

## Car-like console

```
2026-12-28 14:55:28 starting chunk 7 timeout 21600s
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-28-11-55-28
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-28-11-55-28
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-28-11-55-28
[mppi_rl] tuning started
[mppi] tuning started
[mppi] tuning: 10/100000 trials finished; best=10.542678023301546
[mppi] tuning: 20/100000 trials finished; best=10.542678023301546
```

## Diff-drive console

```
[mppi_rl] tuning: 20/100000 trials finished; best=3.0802361721730342
[mppi_rl] tuning: 30/100000 trials finished; best=3.0802361721730342
[mppi_rl] tuning: 40/100000 trials finished; best=3.0802361721730342
[mppi_rl] tuning: 50/100000 trials finished; best=3.064999530189088
[mppi_rl] tuning: 60/100000 trials finished; best=3.064999530189088
[mppi_rl] tuning: 70/100000 trials finished; best=3.064999530189088
[mppi_rl] tuning: 80/100000 trials finished; best=3.064999530189088
[mppi_rl] tuning: 90/100000 trials finished; best=3.037240507577928
```
