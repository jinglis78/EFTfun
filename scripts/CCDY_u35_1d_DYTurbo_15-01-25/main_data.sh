./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25/Tutorial_elmu_data.cfg -o ./results/u35_DYTurbo_15-01-25_data/mt_elmu -m fit > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25/Tutorial_el_data.cfg -o ./results/u35_DYTurbo_15-01-25_data/mt_el -m fit > log_el.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25/Tutorial_mu_data.cfg -o ./results/u35_DYTurbo_15-01-25_data/mt_mu -m fit > log_mu.txt

./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25/Tutorial_elmu_data.cfg -o ./results/u35_DYTurbo_15-01-25_data/mt_elmu_lin -m fit --linear > log_elmu_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25/Tutorial_el_data.cfg -o ./results/u35_DYTurbo_15-01-25_data/mt_el_lin -m fit --linear > log_el_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25/Tutorial_mu_data.cfg -o ./results/u35_DYTurbo_15-01-25_data/mt_mu_lin -m fit --linear > log_mu_lin.txt

