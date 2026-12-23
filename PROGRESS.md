# Car-like tuning progress

Updated: 2026-12-23 05:47:32 MSK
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

- Finished trials: 834 / 1050
- Complete: 25
- Pruned: 809
- Failed: 0
- Trials created: 898
- Trials reporting steps: 128
- Mean step: 30.38 / 35
- Step range: 19 to 35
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
[mppi] tuning: 490/750 trials finished; best=228578.33999626656
[mppi_rl] tuning: 750/750 trials finished; best=7.323823574590764
[mppi_rl] best trial #886: value=7.323823574590764; params={'ma_min_dist_weight': 134.66549382305658, 'ma_av_dist_weight': 169.86266103861357, 'ma_collision_weight': 312.1216262985726, 'goal_weight': 0.1401041399114679, 'decreased_goal_multiplier': 0.1, 'terminal_weight': 365.900498752407, 'jiggle_weight': 19.605541361433545, 'velocity_weight': 29.808389868877036}
[mppi_rl] tuning finished
[mppi_rl] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-22-21-31-29/mppi_rl_config.xml
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc started
[mppi] tuning: 500/750 trials finished; best=228578.33999626656
[mppi_rl] scenario 1/3: circle-car-like-scenario-unc finished
[mppi_rl] scenario 2/3: circle-layered-car-like-scenario-unc started
[mppi] tuning: 510/750 trials finished; best=228578.33999626656
[mppi] tuning: 520/750 trials finished; best=228578.33999626656
[mppi] tuning: 530/750 trials finished; best=228578.33999626656
```
