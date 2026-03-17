python3 ../run/multiple_run.py ../tasks/circle-scenario-unc ../tasks/configs ../results/current 5 5 50 10 --alg mppi_rl_old_large_tun
python3 ../run/multiple_run.py ../tasks/circle-scenario-unc ../tasks/configs ../results/current 5 5 50 10 --alg mppi_large_tun

python3 ../run/multiple_run.py ../tasks/mesh-scenario-unc/dense ../tasks/configs ../results/current  0 1 39 10 --alg mppi_large_tun
python3 ../run/multiple_run.py ../tasks/mesh-scenario-unc/dense ../tasks/configs ../results/current  0 1 39 10 --alg mppi_rl_old_large_tun

python3 ../run/multiple_run.py ../tasks/corridor-scenario-unc ../tasks/configs ../results/current  0 1 19 10 --alg mppi_large_tun
python3 ../run/multiple_run.py ../tasks/corridor-scenario-unc ../tasks/configs ../results/current  0 1 19 10 --alg mppi_rl_old_large_tun   