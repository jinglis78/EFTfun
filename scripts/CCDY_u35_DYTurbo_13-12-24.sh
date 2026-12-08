./bin/eftfun.py -i ./configs/CCDY_u35_DYTurbo_13-12-24/Tutorial_elmu.cfg -o ./results/u35_DYTurbo_13-12-24/mT_elmu_scale98 -m fitpulls  > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_DYTurbo_13-12-24/Tutorial_el.cfg -o ./results/u35_DYTurbo_13-12-24/mT_el_scale98 -m fitpulls > log_el.txt
./bin/eftfun.py -i ./configs/CCDY_u35_DYTurbo_13-12-24/Tutorial_mu.cfg -o ./results/u35_DYTurbo_13-12-24/mT_mu_scale98 -m fitpulls > log_mu.txt

./bin/eftfun.py -i ./configs/CCDY_u35_DYTurbo_13-12-24/Tutorial_elmu.cfg -o ./results/u35_DYTurbo_13-12-24/mT_elmu_lin_scale98 -m fitpulls --linear > log_elmu_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_DYTurbo_13-12-24/Tutorial_el.cfg -o ./results/u35_DYTurbo_13-12-24/mT_el_lin_scale98 -m fitpulls --linear > log_el_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_DYTurbo_13-12-24/Tutorial_mu.cfg -o ./results/u35_DYTurbo_13-12-24/mT_mu_lin_scale98 -m fitpulls --linear > log_mu_lin.txt

