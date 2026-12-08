./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_data_lowmassTest/Tutorial_elmu_4_data.cfg -o ./results/u35_DYTurbo_data_lowmassTest_data/mt_elmu_4 -m fitpulls > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_data_lowmassTest/Tutorial_el_4_data.cfg -o ./results/u35_DYTurbo_data_lowmassTest_data/mt_el_4 -m fitpulls > log_el.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_data_lowmassTest/Tutorial_mu_4_data.cfg -o ./results/u35_DYTurbo_data_lowmassTest_data/mt_mu_4 -m fitpulls > log_mu.txt

./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_data_lowmassTest/Tutorial_elmu_4_data.cfg -o ./results/u35_DYTurbo_data_lowmassTest_data/mt_elmu_4_lin -m fitpulls --linear > log_elmu_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_data_lowmassTest/Tutorial_el_4_data.cfg -o ./results/u35_DYTurbo_data_lowmassTest_data/mt_el_4_lin -m fitpulls --linear > log_el_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_data_lowmassTest/Tutorial_mu_4_data.cfg -o ./results/u35_DYTurbo_data_lowmassTest_data/mt_mu_4_lin -m fitpulls --linear > log_mu_lin.txt

