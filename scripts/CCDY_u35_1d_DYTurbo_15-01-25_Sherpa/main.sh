./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Sherpa/Tutorial_elmu.cfg -o ./results/u35_DYTurbo_15-01-25_Sherpa/mt_elmu -m fitpulls  > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Sherpa/Tutorial_el.cfg -o ./results/u35_DYTurbo_15-01-25_Sherpa/mt_el -m fitpulls > log_el.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Sherpa/Tutorial_mu.cfg -o ./results/u35_DYTurbo_15-01-25_Sherpa/mt_mu -m fitpulls > log_mu.txt

./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Sherpa/Tutorial_elmu.cfg -o ./results/u35_DYTurbo_15-01-25_Sherpa/mt_elmu_lin -m fitpulls --linear > log_elmu_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Sherpa/Tutorial_el.cfg -o ./results/u35_DYTurbo_15-01-25_Sherpa/mt_el_lin -m fitpulls --linear > log_el_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Sherpa/Tutorial_mu.cfg -o ./results/u35_DYTurbo_15-01-25_Sherpa/mt_mu_lin -m fitpulls --linear > log_mu_lin.txt

