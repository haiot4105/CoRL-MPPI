#!/usr/bin/env bash

algorithm="${1:-mppi}"
config_subfolder="${2:-final}"
config_dir="../tasks/configs/${config_subfolder}"

# Example:
# ./run_experiment.sh mppi_rl final
# ./run_experiment.sh mppi final


echo Algorithm: $algorithm
echo Config dir: $config_dir
python3 ../run/multiple_run.py ../tasks/circle-scenario-unc "$config_dir" ../results/current 5 5 50 10 --alg "$algorithm"
python3 ../run/multiple_run.py ../tasks/circle-layered-scenario-unc "$config_dir" ../results/current 0 1 11 10 --alg $algorithm
python3 ../run/multiple_run.py ../tasks/corridor-diag-scenario-unc "$config_dir" ../results/current 1 2 19 10 --alg $algorithm
