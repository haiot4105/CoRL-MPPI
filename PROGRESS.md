# Car-like tuning progress

Updated: 2026-12-22 20:33:24 MSK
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

- Finished trials: 295 / 300
- Complete: 23
- Pruned: 272
- Failed: 0
- Trials created: 300
- Trials reporting steps: 64
- Mean step: 32.62 / 35
- Step range: 25 to 35
- Best completed value: 114292

## Console

```
[mppi_rl] tuning: 250/300 trials finished; best=171434.53522623613
[mppi_rl] tuning: 260/300 trials finished; best=171434.53522623613
[mppi] tuning: 280/300 trials finished; best=400005.30367573496
[mppi_rl] tuning: 270/300 trials finished; best=171434.53522623613
[mppi_rl] tuning: 280/300 trials finished; best=142863.6885686484
[mppi] tuning: 290/300 trials finished; best=371434.3988227821
[mppi_rl] tuning: 290/300 trials finished; best=114292.27350491977
[mppi] tuning: 300/300 trials finished; best=342863.5281859715
[mppi] best trial #278: value=342863.5281859715; params={'ma_min_dist_weight': 155.78066636955316, 'ma_av_dist_weight': 145.88556623422812, 'ma_collision_weight': 423.82205477901294, 'goal_weight': 0.10379393327902114, 'decreased_goal_multiplier': 0.01, 'terminal_weight': 203.80786003640964, 'jiggle_weight': 56.47316275743115, 'velocity_weight': 67.34056182860257}
[mppi] tuning finished
[mppi] XML ready: /home/skrynnik/mppi-rl-project/experiments/tasks/configs/tuning-car-like-2026-12-22-13-32-15/mppi_config.xml
[mppi] scenario 1/3: circle-car-like-scenario-unc started
```
