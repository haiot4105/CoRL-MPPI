# Car-like tuning progress

Updated: 2026-12-23 07:32:52 MSK
Status: running
Host: selectel
Run: 2026-12-23_car-like-continue-10h
Started: 2026-12-23 continuation of the 300-trial studies

## Settings

- Algorithms: mppi and mppi_rl, in parallel
- Previous trials kept: 300 per algorithm
- Additional Optuna trials: 750 per algorithm
- Target finished trials: 1050 per algorithm
- Optuna n_jobs: 64 per algorithm
- Simulation threads: 4
- Peak tuning threads: 512

## mppi

- Finished trials: 1050 / 1050
- Complete: 25
- Pruned: 1025
- Failed: 0
- Trials created: 1050
- Trials reporting steps: 128
- Mean step: 30.68 / 35
- Step range: 20 to 35
- Best completed value: 228578

## mppi_rl

- Finished trials: 1050 / 1050
- Complete: 28
- Pruned: 1022
- Failed: 0
- Trials created: 1050
- Trials reporting steps: 128
- Mean step: 30.00 / 35
- Step range: 12 to 35
- Best completed value: 7.32382

## Console

```
[mppi] tuning: 700/750 trials finished; best=228578.33999626656
[mppi] tuning: 710/750 trials finished; best=228578.33999626656
[mppi] tuning: 720/750 trials finished; best=228578.33999626656
[mppi] tuning: 730/750 trials finished; best=228578.33999626656
[mppi] tuning: 740/750 trials finished; best=228578.33999626656
[mppi] tuning: 750/750 trials finished; best=228578.33999626656
[mppi] best trial #365: value=228578.33999626656; params={'ma_min_dist_weight': 404.23408861837146, 'ma_av_dist_weight': 29.37616492342667, 'ma_collision_weight': 712.1801096868537, 'goal_weight': 0.25883862697203835, 'decreased_goal_multiplier': 0.01, 'terminal_weight': 485.65853307796306, 'jiggle_weight': 14.596616952215209, 'velocity_weight': 109.57757837169044}
[mppi] tuning finished
[mppi] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-22-21-31-29/mppi_config.xml
[mppi] scenario 1/3: circle-car-like-scenario-unc started
[mppi] scenario 1/3: circle-car-like-scenario-unc finished
[mppi] scenario 2/3: circle-layered-car-like-scenario-unc started
```
