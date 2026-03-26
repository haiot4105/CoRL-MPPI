python3 ../run/multiple_run.py ../tasks/circle-scenario-unc ../tasks/configs ../results/current 5 5 50 10 --alg mppi_rl_old_tun
python3 ../run/multiple_run.py ../tasks/mesh-dense-scenario-unc ../tasks/configs ../results/current  0 1 39 10 --alg mppi_rl_old_tun
python3 ../run/multiple_run.py ../tasks/corridor-scenario-unc ../tasks/configs ../results/current  1 2 19 10 --alg mppi_rl_old_tun
python3 ../run/multiple_run.py ../tasks/circle-const-scenario-unc ../tasks/configs ../results/current  0 10 90 10 --alg mppi_rl_old_tun
python3 ../run/multiple_run.py ../tasks/circle-layered-scenarios-unc ../tasks/configs ../results/current  0 1 11 10 --alg mppi_rl_old_tun
python3 ../run/multiple_run.py ../tasks/corridor-diag-scenario-unc ../tasks/configs ../results/current  1 2 19 10 --alg mppi_rl_old_tun
python3 ../run/multiple_run.py ../tasks/corridor-diag-layered-scenario-unc ../tasks/configs ../results/current  0 1 7 10 --alg mppi_rl_old_tun
python3 ../run/multiple_run.py ../tasks/random-scenario-unc ../tasks/configs ../results/current  0 5 49 10 --agents_from 10 --agents_step 10 --agents_to 50 --alg mppi_rl_old_tun