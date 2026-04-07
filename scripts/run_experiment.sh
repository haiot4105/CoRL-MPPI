#!/usr/bin/env bash

algorithm="${1:-mppi_tun}"
config_subfolder="${2:-2026-04-07}"
config_dir="../tasks/configs/${config_subfolder}"

# Example:
# ./run_experiment.sh mppi_rl_old_tun 2026-04-07
# ./run_experiment.sh mppi_tun 2026-04-07


echo Algorithm: $algorithm
echo Config dir: $config_dir
python3 ../run/multiple_run.py ../tasks/circle-scenario-unc "$config_dir" ../results/current 5 5 50 10 --alg "$algorithm"
python3 ../run/multiple_run.py ../tasks/mesh-dense-scenario-unc "$config_dir" ../results/current 0 1 39 10 --alg "$algorithm"
python3 ../run/multiple_run.py ../tasks/corridor-scenario-unc "$config_dir" ../results/current 1 2 19 10 --alg "$algorithm"
python3 ../run/multiple_run.py ../tasks/circle-const-scenario-unc "$config_dir" ../results/current 0 10 90 10 --alg $algorithm
python3 ../run/multiple_run.py ../tasks/circle-layered-scenarios-unc "$config_dir" ../results/current 0 1 11 10 --alg $algorithm
python3 ../run/multiple_run.py ../tasks/corridor-diag-scenario-unc "$config_dir" ../results/current 1 2 19 10 --alg $algorithm
python3 ../run/multiple_run.py ../tasks/corridor-diag-layered-scenario-unc "$config_dir" ../results/current 0 1 7 10 --alg $algorithm
python3 ../run/multiple_run.py ../tasks/random-scenario-unc "$config_dir" ../results/current 0 5 49 10 --agents_from 10 --agents_step 10 --agents_to 50 --alg $algorithm
