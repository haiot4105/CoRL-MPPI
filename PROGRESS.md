# Tuning progress

Updated: 2026-12-27 23:05:06 MSK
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

- Finished trials: 2001
- Complete: 17
- Pruned: 1984
- Failed: 0
- Trials created: 2065
- Trials reporting steps: 320
- Mean step: 26.21 / 45
- Step range: 5 to 45
- Best completed value: 10.5427

### car-like mppi_rl

- Finished trials: 1112
- Complete: 46
- Pruned: 1066
- Failed: 0
- Trials created: 1176
- Trials reporting steps: 320
- Mean step: 34.64 / 45
- Step range: 7 to 45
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

- Finished trials: 496
- Complete: 42
- Pruned: 454
- Failed: 0
- Trials created: 496
- Trials reporting steps: 64
- Mean step: 43.98 / 45
- Step range: 36 to 45
- Best completed value: 3.08024

### diff-drive mppi_n_step

- Finished trials: 1268
- Complete: 15
- Pruned: 1253
- Failed: 0
- Trials created: 1332
- Trials reporting steps: 128
- Mean step: 20.63 / 45
- Step range: 3 to 45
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
[mppi] tuning: 30/100000 trials finished; best=10.542678023301546
[mppi] tuning: 40/100000 trials finished; best=10.542678023301546
[mppi] tuning: 50/100000 trials finished; best=10.542678023301546
[mppi] tuning: 60/100000 trials finished; best=10.542678023301546
[mppi_rl] tuning: 10/100000 trials finished; best=5.916680669864517
[mppi] tuning: 70/100000 trials finished; best=10.542678023301546
[mppi] tuning: 80/100000 trials finished; best=10.542678023301546
[mppi] tuning: 90/100000 trials finished; best=10.542678023301546
```

## Diff-drive console

```
[mppi_rl] tuning: 240/100000 trials finished; best=3.0802361721730342
[mppi_rl] best trial #480: value=3.0802361721730342; params={'ma_min_dist_weight': 27.51405720178263, 'ma_av_dist_weight': 1.5435711261809542, 'ma_collision_weight': 59.7850270543937, 'goal_weight': 975.2516504250598, 'decreased_goal_multiplier': 0.01, 'terminal_weight': 368.8827057602498, 'jiggle_weight': 0.9856721236999255, 'velocity_weight': 444.4142764430545}
[mppi_rl] tuning finished
[mppi_rl] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-diff-drive-2026-12-27-06-44-56/mppi_rl_config.xml
[mppi_rl] scenario 1/3: circle-scenario-unc started
[mppi_n_step] tuning started
[mppi_n_step] tuning: 10/100000 trials finished; best=5.906991397397864
[mppi_n_step] tuning: 20/100000 trials finished; best=5.906991397397864
```
