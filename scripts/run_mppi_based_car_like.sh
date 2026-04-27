#!/usr/bin/env bash

config_subfolder="${1:-2026-04-07}"
shift $(( $# > 0 ? 1 : 0 ))

if [ "$#" -gt 0 ]; then
  algorithms=("$@")
else
  algorithms=(
    "mppi_rl"
    "mppi"
  )
fi

config_dir="../tasks/configs/${config_subfolder}"

# Example:
# ./run_mppi_based_small.sh 2026-04-07 mppi_rl_small_tun mppi_small_tun

tasks=(
  # "../tasks/circle-car-like-scenario-unc 10 10 50 10"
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
