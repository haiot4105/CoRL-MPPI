# Tuning progress

Updated: 2026-12-27 07:31:21 MSK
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

- Finished trials: 801
- Complete: 10
- Pruned: 791
- Failed: 0
- Trials created: 865
- Trials reporting steps: 192
- Mean step: 28.11 / 45
- Step range: 6 to 45
- Best completed value: 22232.5

### car-like mppi_rl

- Finished trials: 705
- Complete: 28
- Pruned: 677
- Failed: 0
- Trials created: 769
- Trials reporting steps: 192
- Mean step: 31.89 / 45
- Step range: 7 to 45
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

- Finished trials: 954
- Complete: 14
- Pruned: 940
- Failed: 0
- Trials created: 1018
- Trials reporting steps: 64
- Mean step: 35.72 / 45
- Step range: 18 to 45
- Best completed value: 6.13087

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `chunk-02-20261227-054328.tgz`
- `latest.tgz`

### Diff-drive

- none yet

## Car-like console

```
[mppi] tuning: 20/100000 trials finished; best=22232.539266258107
[mppi_rl] tuning: 30/100000 trials finished; best=6.295255810339798
[mppi] tuning: 30/100000 trials finished; best=22232.539266258107
[mppi] tuning: 40/100000 trials finished; best=22232.539266258107
[mppi_rl] tuning: 40/100000 trials finished; best=6.295255810339798
[mppi] tuning: 50/100000 trials finished; best=22232.539266258107
[mppi] tuning: 60/100000 trials finished; best=22232.539266258107
[mppi] tuning: 70/100000 trials finished; best=22232.539266258107
```

## Diff-drive console

```
[mppi_n_step] tuning: 880/100000 trials finished; best=6.1308718228317165
[mppi_n_step] tuning: 890/100000 trials finished; best=6.1308718228317165
[mppi_n_step] tuning: 900/100000 trials finished; best=6.1308718228317165
[mppi_n_step] tuning: 910/100000 trials finished; best=6.1308718228317165
[mppi_n_step] tuning: 920/100000 trials finished; best=6.1308718228317165
[mppi_n_step] tuning: 930/100000 trials finished; best=6.1308718228317165
[mppi_n_step] tuning: 940/100000 trials finished; best=6.1308718228317165
[mppi_n_step] tuning: 950/100000 trials finished; best=6.1308718228317165
```
