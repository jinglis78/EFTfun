./bin/eftfun.py -i ./configs/CCDY_u35_1d_name/Tutorial_elmu_8.cfg -o ./results/u35_name/mt_elmu_8 -m fitpulls > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_name/Tutorial_el_8.cfg -o ./results/u35_name/mt_el_8 -m fitpulls > log_el.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_name/Tutorial_mu_8.cfg -o ./results/u35_name/mt_mu_8 -m fitpulls > log_mu.txt

./bin/eftfun.py -i ./configs/CCDY_u35_1d_name/Tutorial_elmu_8.cfg -o ./results/u35_name/mt_elmu_8_lin -m fitpulls --linear > log_elmu_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_name/Tutorial_el_8.cfg -o ./results/u35_name/mt_el_8_lin -m fitpulls --linear > log_el_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_name/Tutorial_mu_8.cfg -o ./results/u35_name/mt_mu_8_lin -m fitpulls --linear > log_mu_lin.txt

