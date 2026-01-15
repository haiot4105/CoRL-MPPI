python3 run/multiple_run.py ../tasks/circle-scenario-unc ../tasks/configs ../results/current 10 10 50 5 --alg mppi
python3 run/multiple_run.py ../tasks/mesh-scenario-unc/dense ../tasks/configs ../results/current  0 5 39 5 --alg mppi
python3 run/multiple_run.py ../tasks/random-scenario-unc ../tasks/configs ../results/current  0 10 49 3 --agents_from 10 --agents_step 15 --agents_to 50 --alg mppi