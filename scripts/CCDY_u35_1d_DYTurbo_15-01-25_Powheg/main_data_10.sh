./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Powheg/Tutorial_elmu_10_data.cfg -o ./results/u35_DYTurbo_15-01-25_Powheg_data/mt_elmu_10 -m fitpulls > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Powheg/Tutorial_el_10_data.cfg -o ./results/u35_DYTurbo_15-01-25_Powheg_data/mt_el_10 -m fitpulls > log_el.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Powheg/Tutorial_mu_10_data.cfg -o ./results/u35_DYTurbo_15-01-25_Powheg_data/mt_mu_10 -m fitpulls > log_mu.txt

./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Powheg/Tutorial_elmu_10_data.cfg -o ./results/u35_DYTurbo_15-01-25_Powheg_data/mt_elmu_10_lin -m fitpulls --linear > log_elmu_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Powheg/Tutorial_el_10_data.cfg -o ./results/u35_DYTurbo_15-01-25_Powheg_data/mt_el_10_lin -m fitpulls --linear > log_el_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_15-01-25_Powheg/Tutorial_mu_10_data.cfg -o ./results/u35_DYTurbo_15-01-25_Powheg_data/mt_mu_10_lin -m fitpulls --linear > log_mu_lin.txt

