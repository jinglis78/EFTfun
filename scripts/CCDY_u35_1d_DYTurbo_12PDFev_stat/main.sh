./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_12PDFev_stat/Tutorial_elmu.cfg -o ./results/u35_DYTurbo_12PDFev_stat/mt_elmu -m fitpulls > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_12PDFev_stat/Tutorial_el.cfg -o ./results/u35_DYTurbo_12PDFev_stat/mt_el -m fitpulls > log_el.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_12PDFev_stat/Tutorial_mu.cfg -o ./results/u35_DYTurbo_12PDFev_stat/mt_mu -m fitpulls > log_mu.txt

./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_12PDFev_stat/Tutorial_elmu.cfg -o ./results/u35_DYTurbo_12PDFev_stat/mt_elmu_lin -m fitpulls --linear > log_elmu_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_12PDFev_stat/Tutorial_el.cfg -o ./results/u35_DYTurbo_12PDFev_stat/mt_el_lin -m fitpulls --linear > log_el_lin.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_12PDFev_stat/Tutorial_mu.cfg -o ./results/u35_DYTurbo_12PDFev_stat/mt_mu_lin -m fitpulls --linear > log_mu_lin.txt

