./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_25-02-25_68/Tutorial_elmu_12.cfg -o ./results/u35_DYTurbo_25-02-25_68/mt_elmu_12 -m fitpulls > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_25-02-25_68/Tutorial_el_12.cfg -o ./results/u35_DYTurbo_25-02-25_68/mt_el_12 -m fitpulls > log_el.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_25-02-25_68/Tutorial_mu_12.cfg -o ./results/u35_DYTurbo_25-02-25_68/mt_mu_12 -m fitpulls > log_mu.txt

./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_25-02-25_68/Tutorial_elmu_12.cfg -o ./results/u35_DYTurbo_25-02-25_68/mt_elmu_12_lin -m fitpulls --linear > log_elmu_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_25-02-25_68/Tutorial_el_12.cfg -o ./results/u35_DYTurbo_25-02-25_68/mt_el_12_lin -m fitpulls --linear > log_el_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_25-02-25_68/Tutorial_mu_12.cfg -o ./results/u35_DYTurbo_25-02-25_68/mt_mu_12_lin -m fitpulls --linear > log_mu_lin.txt

