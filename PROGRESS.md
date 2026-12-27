# Tuning progress

Updated: 2026-12-27 16:33:26 MSK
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

- Finished trials: 1507
- Complete: 13
- Pruned: 1494
- Failed: 0
- Trials created: 1571
- Trials reporting steps: 256
- Mean step: 28.22 / 45
- Step range: 6 to 45
- Best completed value: 11.0495

### car-like mppi_rl

- Finished trials: 941
- Complete: 40
- Pruned: 901
- Failed: 0
- Trials created: 1005
- Trials reporting steps: 256
- Mean step: 36.85 / 45
- Step range: 10 to 45
- Best completed value: 5.93734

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

- Finished trials: 250
- Complete: 7
- Pruned: 243
- Failed: 0
- Trials created: 282
- Trials reporting steps: 64
- Mean step: 27.77 / 45
- Step range: 8 to 45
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
[mppi] tuning: 260/100000 trials finished; best=11.04946805871535
[mppi] tuning: 270/100000 trials finished; best=11.04946805871535
[mppi] tuning: 280/100000 trials finished; best=11.04946805871535
[mppi] tuning: 290/100000 trials finished; best=11.04946805871535
[mppi] tuning: 300/100000 trials finished; best=11.04946805871535
[mppi] tuning: 310/100000 trials finished; best=11.04946805871535
[mppi] tuning: 320/100000 trials finished; best=11.04946805871535
[mppi] tuning: 330/100000 trials finished; best=11.04946805871535
```

## Diff-drive console

```
[mppi] tuning finished
[mppi] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-diff-drive-2026-12-27-06-44-56/mppi_config.xml
[mppi] scenario 1/3: circle-scenario-unc started
[mppi_rl] tuning started
[mppi] scenario 1/3: circle-scenario-unc finished
[mppi] scenario 2/3: circle-layered-scenario-unc started
[mppi] scenario 2/3: circle-layered-scenario-unc finished
[mppi] scenario 3/3: corridor-diag-scenario-unc started
```
