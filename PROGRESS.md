# Car-like tuning progress

Updated: 2026-12-22 21:33:36 MSK
Status: running
Host: selectel
Run: 2026-12-22_car-like-njobs64
Started: 2026-12-22 16:32 MSK

## Settings

- Algorithms: mppi and mppi_rl, in parallel
- Optuna trials: 300 per algorithm
- Optuna n_jobs: 64 per algorithm
- Simulation threads: 4
- Peak tuning threads: 512

## mppi

- Finished trials: 300 / 300
- Complete: 22
- Pruned: 278
- Failed: 0
- Trials created: 300
- Trials reporting steps: 64
- Mean step: 32.33 / 35
- Step range: 28 to 35
- Best completed value: 342864

## mppi_rl

- Finished trials: 300 / 300
- Complete: 23
- Pruned: 277
- Failed: 0
- Trials created: 300
- Trials reporting steps: 64
- Mean step: 32.62 / 35
- Step range: 25 to 35
- Best completed value: 114292

## Console

```
[mppi_rl] best trial #105: value=114292.27350491977; params={'ma_min_dist_weight': 60.686271020295074, 'ma_av_dist_weight': 64.14112199923358, 'ma_collision_weight': 388.3950306697604, 'goal_weight': 0.10616026523677677, 'decreased_goal_multiplier': 0.1, 'terminal_weight': 236.61110676565949, 'jiggle_weight': 27.00792120356809, 'velocity_weight': 24.87366437316615}
[mppi_rl] tuning finished
[mppi_rl] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-22-13-32-15/mppi_rl_config.xml
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc started
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc finished
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc started
[mppi] scenario 2/3: circle-layered-car-like-scenario-unc finished
[mppi] scenario 3/3: corridor-diag-car-like-scenario-unc started
[mppi] scenario 3/3: corridor-diag-car-like-scenario-unc finished
[mppi] finished in 15964.8s; errors: 0
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc finished
[mppi_rl] scenario 3/3: corridor-diag-car-like-scenario-unc started
```
