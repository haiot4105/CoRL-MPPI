# Tuning progress

Updated: 2026-12-27 06:01:01 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 3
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

- Finished trials: 726
- Complete: 10
- Pruned: 716
- Failed: 0
- Trials created: 790
- Trials reporting steps: 192
- Mean step: 23.51 / 45
- Step range: 4 to 45
- Best completed value: 22232.5

### car-like mppi_rl

- Finished trials: 666
- Complete: 28
- Pruned: 638
- Failed: 0
- Trials created: 730
- Trials reporting steps: 192
- Mean step: 27.00 / 45
- Step range: 2 to 45
- Best completed value: 6.29526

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

- Finished trials: 599
- Complete: 13
- Pruned: 586
- Failed: 0
- Trials created: 663
- Trials reporting steps: 64
- Mean step: 33.69 / 45
- Step range: 17 to 45
- Best completed value: 9.17989

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `chunk-02-20261227-054328.tgz`
- `latest.tgz`

### Diff-drive

- none yet

## Car-like console

```
car_like_mppi_orca.yaml timeout 21600
car_like_mppi_rl.yaml timeout 21600
2026-12-27 05:43:32 starting chunk 3 timeout 21600s
Configs: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-27-02-43-32
Results: /home/skrynnik/mppi-rl-project/experiments/results/tuning-car-like-2026-12-27-02-43-32
Logs: /home/skrynnik/mppi-rl-project/experiments/run/pipeline/logs/tuning-car-like-2026-12-27-02-43-32
[mppi] tuning started
[mppi_rl] tuning started
```

## Diff-drive console

```
[mppi_n_step] tuning: 520/100000 trials finished; best=9.179893942377328
[mppi_n_step] tuning: 530/100000 trials finished; best=9.179893942377328
[mppi_n_step] tuning: 540/100000 trials finished; best=9.179893942377328
[mppi_n_step] tuning: 550/100000 trials finished; best=9.179893942377328
[mppi_n_step] tuning: 560/100000 trials finished; best=9.179893942377328
[mppi_n_step] tuning: 570/100000 trials finished; best=9.179893942377328
[mppi_n_step] tuning: 580/100000 trials finished; best=9.179893942377328
[mppi_n_step] tuning: 590/100000 trials finished; best=9.179893942377328
```
