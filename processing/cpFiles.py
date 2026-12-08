import os
import shutil
import glob

# Source directories
direcs = [
    #"/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/eft_fun_top/eft-fun/results/u35_DYTurbo_expected/",
    "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/eft_fun_top/eft-fun/results/u35_DYTurbo_15-01-25_data/"
]

# Subdirectories to check
subdirs = ["mt_el", "mt_mu", "mt_elmu", "mt_el_lin", "mt_mu_lin", "mt_elmu_lin"]

# Destination directory
dest_dir = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/paper/ANA-STDM-2018-41-INT1/figures/EFT/"

# Ensure destination directory exists
os.makedirs(dest_dir, exist_ok=True)

# Loop over source directories
for base_dir in direcs:
    for sub in subdirs:
        full_sub_dir = os.path.join(base_dir, sub)
        
        if os.path.exists(full_sub_dir):
            # Find all matching PDF files
            #pdf_files = glob.glob(os.path.join(full_sub_dir, "c_pulls_*.pdf"))
            pdf_files = glob.glob(os.path.join(full_sub_dir, "c_correlationPOIs.pdf"))
            
            for pdf_file in pdf_files:
                filename = os.path.basename(pdf_file)
                
                # If "lin" is in the subdirectory name, modify the filename
                '''
                if "data" in base_dir:
                    if "lin" in sub:
                        filename = filename.replace(".pdf", "_data.pdf")
                    else:
                        filename = filename.replace(".pdf", "_data.pdf")
                else:
                    if "lin" in sub:
                        filename = filename.replace(".pdf", "_lin.pdf")
                    else:
                        filename = filename.replace(".pdf", ".pdf")
                '''
                filename = filename.replace(".pdf", "_"+sub+".pdf")
                
                dest_path = os.path.join(dest_dir, filename)
                
                # Copy the file
                shutil.copy(pdf_file, dest_path)
                print(f"Copied: {pdf_file} -> {dest_path}")
        else:
            print(f"Directory not found: {full_sub_dir}")
