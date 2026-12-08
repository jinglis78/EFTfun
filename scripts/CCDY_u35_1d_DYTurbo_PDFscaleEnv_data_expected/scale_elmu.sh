# With i eigenvectors
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/Tutorial_elmu_scale1.cfg -o ./results/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/mt_elmu_scale1 -m pulls > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/Tutorial_elmu_scale2.cfg -o ./results/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/mt_elmu_scale2 -m pulls > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/Tutorial_elmu_scale3.cfg -o ./results/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/mt_elmu_scale3 -m pulls > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/Tutorial_elmu_scale4.cfg -o ./results/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/mt_elmu_scale4 -m pulls > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/Tutorial_elmu_scale5.cfg -o ./results/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/mt_elmu_scale5 -m pulls > log_elmu.txt
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/Tutorial_elmu_scale6.cfg -o ./results/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/mt_elmu_scale6 -m pulls > log_elmu.txt

# With envelope
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/Tutorial_elmu_scaleEnv_orig.cfg -o ./results/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/mt_elmu_scaleEnv_orig -m pulls > log_elmu.txt

# With original scale directions
./bin/eftfun.py -i ./configs/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/Tutorial_elmu_scale_orig.cfg -o ./results/CCDY_u35_1d_DYTurbo_PDFscaleEnv_data_expected/mt_elmu_scale_orig -m pulls > log_elmu.txt