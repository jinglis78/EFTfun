./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_27-02-25_68/Tutorial_elmu_2_data.cfg -o ./results/u35_DYTurbo_27-02-25_68_data/mt_elmu_2 -m fitpulls > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_27-02-25_68/Tutorial_el_2_data.cfg -o ./results/u35_DYTurbo_27-02-25_68_data/mt_el_2 -m fitpulls > log_el.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_27-02-25_68/Tutorial_mu_2_data.cfg -o ./results/u35_DYTurbo_27-02-25_68_data/mt_mu_2 -m fitpulls > log_mu.txt

./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_27-02-25_68/Tutorial_elmu_2_data.cfg -o ./results/u35_DYTurbo_27-02-25_68_data/mt_elmu_2_lin -m fitpulls --linear > log_elmu_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_27-02-25_68/Tutorial_el_2_data.cfg -o ./results/u35_DYTurbo_27-02-25_68_data/mt_el_2_lin -m fitpulls --linear > log_el_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_27-02-25_68/Tutorial_mu_2_data.cfg -o ./results/u35_DYTurbo_27-02-25_68_data/mt_mu_2_lin -m fitpulls --linear > log_mu_lin.txt

