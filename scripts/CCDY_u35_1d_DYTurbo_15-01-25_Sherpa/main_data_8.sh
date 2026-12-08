./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Sherpa/Tutorial_elmu_8_data.cfg -o ./results/u35_DYTurbo_15-01-25_Sherpa_data/mt_elmu_8 -m fitpulls > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Sherpa/Tutorial_el_8_data.cfg -o ./results/u35_DYTurbo_15-01-25_Sherpa_data/mt_el_8 -m fitpulls > log_el.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Sherpa/Tutorial_mu_8_data.cfg -o ./results/u35_DYTurbo_15-01-25_Sherpa_data/mt_mu_8 -m fitpulls > log_mu.txt

./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Sherpa/Tutorial_elmu_8_data.cfg -o ./results/u35_DYTurbo_15-01-25_Sherpa_data/mt_elmu_8_lin -m fitpulls --linear > log_elmu_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Sherpa/Tutorial_el_8_data.cfg -o ./results/u35_DYTurbo_15-01-25_Sherpa_data/mt_el_8_lin -m fitpulls --linear > log_el_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Sherpa/Tutorial_mu_8_data.cfg -o ./results/u35_DYTurbo_15-01-25_Sherpa_data/mt_mu_8_lin -m fitpulls --linear > log_mu_lin.txt

