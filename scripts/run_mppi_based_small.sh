#!/usr/bin/env bash

config_subfolder="${1:-30-03-2026}"
shift $(( $# > 0 ? 1 : 0 ))

if [ "$#" -gt 0 ]; then
  algorithms=("$@")
else
  algorithms=(
    "mppi_rl_old_small_tun"
    "mppi_small_tun"
  )
fi

config_dir="../tasks/configs/${config_subfolder}"

# Example:
# ./run_mppi_based_small.sh 30-03-2026 mppi_rl_old_small_tun mppi_small_tun

tasks=(
  "../tasks/circle-scenario-unc 5 5 50 10"
  "../tasks/mesh-dense-scenario-unc 0 1 39 10"
  "../tasks/corridor-scenario-unc 0 1 19 10"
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
