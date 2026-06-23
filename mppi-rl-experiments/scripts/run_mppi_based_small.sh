#!/usr/bin/env bash

config_subfolder="${1:-2026-05-15}"
shift $(( $# > 0 ? 1 : 0 ))

if [ "$#" -gt 0 ]; then
  algorithms=("$@")
else
  algorithms=(
    "mppi_rl_small"
    "mppi_small"
  )
fi

config_dir="../tasks/configs/${config_subfolder}"

# Example:
# ./run_mppi_based_small.sh 2026-05-15 mppi_rl_small mppi_small

tasks=(
  "../tasks/circle-scenario-unc 5 5 50 10"
  "../tasks/circle-layered-scenario-unc 0 1 11 10"
  "../tasks/corridor-diag-scenario-unc 1 2 19 10"
  "../tasks/random-scenario-unc 0 5 49 10 --agents_from 10 --agents_step 10 --agents_to 50"
)

echo "Config dir: $config_dir"
echo "Algorithms: ${algorithms[*]}"

for task_spec in "${tasks[@]}"; do
  read -r -a task_args <<< "$task_spec"
  task_dir="${task_args[0]}"
  start="${task_args[1]}"
  step="${task_args[2]}"
  end="${task_args[3]}"
  runs="${task_args[4]}"
  extra_args=("${task_args[@]:5}")

  echo Task: $task_dir Start: $start Step: $step End: $end Runs: $runs Extra args: ${extra_args[*]}
  for algorithm in "${algorithms[@]}"; do
    python3 ../run/multiple_run.py "$task_dir" "$config_dir" ../results/current "$start" "$step" "$end" "$runs" "${extra_args[@]}" --alg "$algorithm"
  done
done
