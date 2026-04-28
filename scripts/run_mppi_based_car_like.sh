#!/usr/bin/env bash

config_subfolder="${1:-2026-04-28}"
shift $(( $# > 0 ? 1 : 0 ))

if [ "$#" -gt 0 ]; then
  algorithms=("$@")
else
  algorithms=(
    "mppi_rl_tun"
    "mppi_tun"
  )
fi

config_dir="../tasks/configs/${config_subfolder}"

# Example:
# ./run_mppi_based_car_like.sh car-like mppi_rl mppi

tasks=(
  "../tasks/car-like/circle-car-like-scenario-unc 5 5 50 10"
   "../tasks/car-like/circle-layered-car-like-scenarios-unc 0 1 11 10"
   "../tasks/car-like/corridor-car-like-scenario-unc 1 2 19 10"
)

echo "Config dir: $config_dir"
echo "Algorithms: ${algorithms[*]}"

for task_spec in "${tasks[@]}"; do
  read -r task_dir start step end runs <<< "$task_spec"
  echo Task: $task_dir Start: $start Step: $step End: $end Runs: $runs
  for algorithm in "${algorithms[@]}"; do
    python3 ../run/multiple_run.py "$task_dir" "$config_dir" ../results/current "$start" "$step" "$end" "$runs" --alg "$algorithm"
  done
done
