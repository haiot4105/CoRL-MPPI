# Tuning progress

Updated: 2026-12-27 06:46:11 MSK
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

- Finished trials: 757
- Complete: 10
- Pruned: 747
- Failed: 0
- Trials created: 821
- Trials reporting steps: 192
- Mean step: 26.03 / 45
- Step range: 6 to 45
- Best completed value: 22232.5

### car-like mppi_rl

- Finished trials: 692
- Complete: 28
- Pruned: 664
- Failed: 0
- Trials created: 756
- Trials reporting steps: 192
- Mean step: 29.42 / 45
- Step range: 5 to 45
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

- Finished trials: 782
- Complete: 13
- Pruned: 769
- Failed: 0
- Trials created: 846
- Trials reporting steps: 64
- Mean step: 34.44 / 45
- Step range: 18 to 45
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
[mppi] tuning started
[mppi_rl] tuning started
[mppi_rl] tuning: 10/100000 trials finished; best=6.295255810339798
[mppi_rl] tuning: 20/100000 trials finished; best=6.295255810339798
[mppi] tuning: 10/100000 trials finished; best=22232.539266258107
[mppi] tuning: 20/100000 trials finished; best=22232.539266258107
[mppi_rl] tuning: 30/100000 trials finished; best=6.295255810339798
[mppi] tuning: 30/100000 trials finished; best=22232.539266258107
```

## Diff-drive console

```
[mppi_n_step] tuning: 710/100000 trials finished; best=9.179893942377328
[mppi_n_step] tuning: 720/100000 trials finished; best=9.179893942377328
[mppi_n_step] tuning: 730/100000 trials finished; best=9.179893942377328
[mppi_n_step] tuning: 740/100000 trials finished; best=9.179893942377328
[mppi_n_step] tuning: 750/100000 trials finished; best=9.179893942377328
[mppi_n_step] tuning: 760/100000 trials finished; best=9.179893942377328
[mppi_n_step] tuning: 770/100000 trials finished; best=9.179893942377328
[mppi_n_step] tuning: 780/100000 trials finished; best=9.179893942377328
```
