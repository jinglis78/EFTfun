from processingUtils import Processor
import ROOT 
import re
import os
import shutil

# Link to the eft-fun directory
basedir = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/eft_fun_top/eft-fun/"

# The main identifier for the fit configs, results, and scripts folders
name = "DYTurbo_27-02-25_68"

# Where the base configs (mt_{elmu/el/mu}.cfg) are, relatove to the template directory
templates = "DYTurbo_68"

# Instantiate the Processor class - this will define the path to the configs and running scripts
#       config and script directory are both called CCDY_u35_1d_{name}
processor = Processor(basedir, name)

config_folder = processor.config_dir
template_folder = processor.template_dir

# Use the config templates, these define the nominal fits
el_template = template_folder+templates+"/mt_el.cfg"
mu_template = template_folder+templates+"/mt_mu.cfg"
elmu_template = template_folder+templates+"/mt_elmu.cfg"

# Copy the Tutorial.cfg from template_folder to config_folder
for file in os.listdir(template_folder):
    source_file = os.path.join(template_folder, file)
    if os.path.isfile(source_file) and re.match(r".*\.cfg$", file):
        shutil.copy(source_file, config_folder)
        
print("Copied Tutorial.cfg's")
        
# Copy the mt_{elmu/el/mu}.cfg files
shutil.copy(el_template, config_folder)
shutil.copy(mu_template, config_folder)
shutil.copy(elmu_template, config_folder)

print("Copied mt_{elmu/el/mu}.cfg")

# Make the scale PCA configs
#processor.scaleConfig(el_template)
#processor.scaleConfig(mu_template)
#processor.scaleConfig(elmu_template)

#print("Made scale configs")

# Make the data config files
processor.dataConfig(elmu_template)
processor.dataConfig(el_template)
processor.dataConfig(mu_template)

# Make the injection test config files
#processor.injectionConfig(elmu_template)

print("Made injection-test configs")

# Make the clipping config files
#processor.clippingConfig(elmu_template)
print("Made clipping configs")

# Make the config files where low mass bins are memoved sequentially
#processor.highmassConfig(elmu_template)
#processor.highmassConfig(el_template)
#processor.highmassConfig(mu_template)
#print("Made high-mass configs")


print("All configs in ", config_folder)

# Make the scripts directory
processor.makeScriptsDir()

print("Made scripts")