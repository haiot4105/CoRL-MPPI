#!/usr/bin/env bash

config_subfolder="${1:-2026-05-18}"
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
# ./run_mppi_based_car_like.sh 2026-05-18 car-like mppi_rl mppi

tasks=(
  "../tasks/car-like/circle-car-like-scenario-unc 5 5 50 10"
   "../tasks/car-like/circle-layered-car-like-scenario-unc 0 1 11 10"
   "../tasks/car-like/corridor-diag-car-like-scenario-unc 1 2 19 10"
   "../tasks/car-like/random-car-like-scenario-unc 0 5 49 10 --agents_from 10 --agents_step 10 --agents_to 50"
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
