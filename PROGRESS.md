# Tuning progress

Updated: 2026-12-27 05:30:55 MSK
Car-like status: running
Diff-drive status: running
Host: selectel
Started: 2026-12-26 12:42:01 MSK
Deadline: 2026-12-29 00:42:01 MSK
Car-like chunk: 2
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

- Finished trials: 724
- Complete: 10
- Pruned: 714
- Failed: 0
- Trials created: 724
- Trials reporting steps: 128
- Mean step: 33.04 / 45
- Step range: 15 to 45
- Best completed value: 22232.5

### car-like mppi_rl

- Finished trials: 657
- Complete: 28
- Pruned: 629
- Failed: 0
- Trials created: 657
- Trials reporting steps: 128
- Mean step: 38.56 / 45
- Step range: 15 to 45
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

- Finished trials: 459
- Complete: 12
- Pruned: 447
- Failed: 0
- Trials created: 523
- Trials reporting steps: 64
- Mean step: 32.91 / 45
- Step range: 17 to 45
- Best completed value: 44450.5

## Result archives

### Car-like

- `chunk-01-20261226-212304.tgz`
- `latest.tgz`

### Diff-drive

- none yet

## Car-like console

```
[mppi] finished in 26137.0s; errors: 0
[mppi_rl] tuning: 230/100000 trials finished; best=6.295255810339798
[mppi_rl] best trial #457: value=6.295255810339798; params={'ma_min_dist_weight': 255.576243527245, 'ma_av_dist_weight': 1.6560776662206913, 'ma_collision_weight': 46.062855521415344, 'goal_weight': 316.1078507683072, 'decreased_goal_multiplier': 0.001, 'terminal_weight': 159.09701368373848, 'jiggle_weight': 37.5136140640573, 'velocity_weight': 233.15840767173734}
[mppi_rl] tuning finished
[mppi_rl] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-26-18-23-08/mppi_rl_config.xml
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc started
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc finished
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc started
```

## Diff-drive console

```
[mppi_n_step] tuning: 380/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 390/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 400/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 410/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 420/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 430/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 440/100000 trials finished; best=44450.509224452486
[mppi_n_step] tuning: 450/100000 trials finished; best=44450.509224452486
```
