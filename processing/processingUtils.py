"""Helpers that write CCDY config variants (clipping, data, scale PCA) and run scripts."""
import re
import os
import ROOT
import shutil

class Processor:
    # _____ Variables ______
    def __init__(self, basedir, name):
        
        self.name = name
        self.basedir = basedir
        
        # Define the scripts, config, and template directories
        self.script_dir = basedir + "scripts/CCDY_u35_1d_"+name+"/"
        self.config_dir = basedir + "configs/CCDY_u35_1d_"+name+"/"
        self.template_dir = basedir + "processing/templates/"
        
        # Make the scripts and config directories
        
        # Override directories if they exist
        if os.path.exists(self.script_dir):
            shutil.rmtree(self.script_dir) 
        os.makedirs(self.script_dir)  
        
        if os.path.exists(self.config_dir):
            shutil.rmtree(self.config_dir) 
        os.makedirs(self.config_dir)  

        # Do not override directories if they exist
        #os.makedirs(self.script_dir, exist_ok=True)
        #os.makedirs(self.config_dir, exist_ok=True)
        
        # Original scale direction
        self.scaleOrig = {
                "elmu": [
                    "{sm} scaleMuR05MuF05 = {rel lin keepnorm} 0.031609 0.039574 0.043626 0.045709 0.047449 0.045826 0.048197 0.045883 0.049521 0.056268 0.052400 0.074672",
                    "{sm} scaleMuR05MuF1 = {rel lin keepnorm} 0.066405 0.070963 0.072870 0.075125 0.080207 0.080206 0.083384 0.084667 0.087428 0.097703 0.095595 0.121940",
                    "{sm} scaleMuR1MuF05 = {rel lin keepnorm} -0.031726 -0.026050 -0.022864 -0.019254 -0.015824 -0.016905 -0.017538 -0.022848 -0.018200 -0.008896 -0.014841 -0.011450",
                    "{sm} scaleMuR1MuF2 = {rel lin keepnorm} 0.011241 0.014111 0.015639 0.016775 0.017297 0.015942 0.016837 0.014272 0.015802 0.020889 0.011545 0.011523",
                    "{sm} scaleMuR2MuF1 = {rel lin keepnorm} -0.036556 -0.040325 -0.042332 -0.044442 -0.044423 -0.047402 -0.049871 -0.054065 -0.056162 -0.053663 -0.062991 -0.066939",
                    "{sm} scaleMuR2MuF2 = {rel lin keepnorm} -0.028074 -0.029756 -0.031828 -0.032047 -0.032738 -0.036458 -0.040352 -0.043399 -0.049422 -0.049046 -0.060250 -0.068441"
                ],
                "el": [
                    "{sm} scaleMuR05MuF05 = {rel lin keepnorm} 0.031861 0.040155 0.043241 0.046058 0.047015 0.046169 0.048263 0.043560 0.045644 0.056643 0.060909 0.067769",
                    "{sm} scaleMuR05MuF1 = {rel lin keepnorm} 0.066688 0.070998 0.072594 0.075412 0.079313 0.080926 0.082411 0.084822 0.086752 0.098786 0.105632 0.113284",
                    "{sm} scaleMuR1MuF05 = {rel lin keepnorm} -0.031534 -0.025693 -0.022657 -0.019557 -0.016075 -0.017282 -0.017108 -0.025166 -0.013533 -0.009628 -0.015956 -0.016567",
                    "{sm} scaleMuR1MuF2 = {rel lin keepnorm} 0.010811 0.014187 0.015656 0.016938 0.017164 0.015994 0.015855 0.014397 0.015361 0.018314 0.012365 0.011617",
                    "{sm} scaleMuR2MuF1 = {rel lin keepnorm} -0.036378 -0.039990 -0.042326 -0.044122 -0.044627 -0.046038 -0.049586 -0.053465 -0.055960 -0.053777 -0.061554 -0.067727",
                    "{sm} scaleMuR2MuF2 = {rel lin keepnorm} -0.028124 -0.029442 -0.031521 -0.031757 -0.032991 -0.034834 -0.040494 -0.041208 -0.049115 -0.049004 -0.058727 -0.073725"
                ],
                "mu": [
                    "{sm} scaleMuR05MuF05 = {rel lin keepnorm} 0.031735 0.039864 0.043433 0.045884 0.047232 0.045997 0.048230 0.044721 0.047582 0.056455 0.056654 0.071220",
                    "{sm} scaleMuR05MuF1 = {rel lin keepnorm} 0.066547 0.070981 0.072732 0.075269 0.079760 0.080566 0.082897 0.084745 0.087090 0.098244 0.100613 0.117612",
                    "{sm} scaleMuR1MuF05 = {rel lin keepnorm} -0.031630 -0.025871 -0.022760 -0.019405 -0.015949 -0.017093 -0.017323 -0.024007 -0.015866 -0.009262 -0.015399 -0.014009",
                    "{sm} scaleMuR1MuF2 = {rel lin keepnorm} 0.011026 0.014149 0.015648 0.016857 0.017230 0.015968 0.016346 0.014335 0.015581 0.019602 0.011955 0.011570",
                    "{sm} scaleMuR2MuF1 = {rel lin keepnorm} -0.036467 -0.040157 -0.042329 -0.044282 -0.044525 -0.046720 -0.049728 -0.053765 -0.056061 -0.053720 -0.062273 -0.067333",
                    "{sm} scaleMuR2MuF2 = {rel lin keepnorm} -0.028099 -0.029599 -0.031675 -0.031902 -0.032865 -0.035646 -0.040423 -0.042304 -0.049268 -0.049025 -0.059488 -0.071083"
                ]
            }
        
        # Envelope of original scale directions
        self.scaleEnv = {
                "elmu": "{sm} scaleEnv = {rel lin keepnorm} 0.066547 0.070981 0.072732 0.075269 0.079760 0.080566 0.082897 0.084745 0.087090 0.098244 0.100613 0.117612",
                "el": "{sm} scaleEnv = {rel lin keepnorm} 0.066405 0.070963 0.072870 0.075125 0.080207 0.080206 0.083384 0.084667 0.087428 0.097703 0.095595 0.121940",
                "mu": "{sm} scaleEnv = {rel lin keepnorm} 0.066688 0.070998 0.072594 0.075412 0.079313 0.080926 0.082411 0.084822 0.086752 0.098786 0.105632 0.113284"
            }
        
    # ______________________
    
    # _____ Helper functions ______
    
    # Extracting numbers from line containing "name" in the config_file 
    def extract(self, name, config_file):
        try:
            with open(config_file, 'r') as file:
                for line in file:
                    # Check if the line contains "name ="
                    if line.strip().startswith(name):
                        # Extract the part after the equals sign and strip whitespace, also removing the curly brackets and anything in them
                        return re.sub(r"\{.*?\}", "", line.split("=", 1)[1]).strip()
            raise ValueError(f"The name '{name}' was not found in the file '{config_file}'.")
        except FileNotFoundError:
            raise FileNotFoundError(f"The file '{config_file}' does not exist.")
        
    # ______________________________

    # _____ Making config files ______    
    # Need to specify:
    #       base_config: the base config to modify (e.g. mt_el.cfg)

    # Create clipping config files (mt_elmu_1.cfg, mt_elmu_2.cfg, ...)
    def clippingConfig(self, base_config):
        for n_bins in range(12):
            file_number = 12 - n_bins
            new_cfg_path = self.config_dir+f"mt_elmu_{file_number}.cfg"
            
            with open(new_cfg_path, 'w') as output:
                # Open and read the config file
                with open(base_config, 'r') as f:
                    for line in f:
                        # Check if the line contains an equals sign but does not contain "lumi" or "name"
                        if "=" in line and "lumi" not in line and "name" not in line:
                            # Extract the part to the right of the equals sign
                            right_side = line.split(" = ")[1].strip()

                            # Split by spaces to get individual elements
                            elements = right_side.split()

                            # Remove the last `n_bins` elements from the list
                            new_elements = elements[:-n_bins] if n_bins <= len(elements) else elements
                            
                            if n_bins == 0:
                                new_elements = elements
                                

                            # Reconstruct the line in the same format
                            left_side = line.split(" = ")[0].strip()
                            new_line = f"{left_side} = {' '.join(new_elements)}\n"

                            # Write the new line to the output file
                            output.write(new_line)
                        else:
                            # Write the original line to the output file as-is
                            output.write(line)
    
    # _____ Making config files ______    
    # Need to specify:
    #       base_config: the base config to modify (e.g. mt_el.cfg)

    # Create config files where the first n bins are removed (mt_elmu_1.cfg, mt_elmu_2.cfg, ...)
    def highmassConfig(self, base_config):
        
        print (base_config)
        
        for n_bins in range(12):
            file_number = 12 - n_bins
            
            
            new_cfg_path = "bad.cfg"
            if "_elmu" in base_config:
                new_cfg_path = self.config_dir+f"mt_elmu_{file_number}.cfg"
            elif "_el" in base_config:
                new_cfg_path = self.config_dir+f"mt_el_{file_number}.cfg"
            elif "_mu" in base_config:
                new_cfg_path = self.config_dir+f"mt_mu_{file_number}.cfg"
            print (new_cfg_path )
            
            
            with open(new_cfg_path, 'w') as output:
                # Open and read the config file
                with open(base_config, 'r') as f:
                    for line in f:
                        # Check if the line contains an equals sign but does not contain "lumi" or "name"
                        if "=" in line and "lumi" not in line and "name" not in line:
                            # Extract the part to the right of the equals sign
                            right_side = line.split(" = ")[1].strip()
                              
                            # Extract the text inside the curly brackets
                            curly_bracket_text = re.findall(r"\{.*?\}", right_side)
                            # Remove the text inside the curly brackets
                            right_side = re.sub(r"\{.*?\}", "", right_side).strip()

                            # Split by spaces to get individual elements
                            elements = right_side.split()
                            #print (curly_bracket_text)
                            
                            

                            # Remove the first `n_bins` elements from the list
                            new_elements = elements[n_bins:] if n_bins <= len(elements) else elements
                            
                            if n_bins == 0:
                                new_elements = elements
                                

                            # Reconstruct the line in the same format
                            left_side = line.split(" = ")[0].strip()
                            new_line = f"{left_side} = {' '.join(new_elements)}\n"
                            if curly_bracket_text != []:  
                                new_line = f"{left_side} = {curly_bracket_text[0]} {' '.join(new_elements)}\n"

                            # Write the new line to the output file
                            output.write(new_line)
                        else:
                            # Write the original line to the output file as-is
                            output.write(line)
   
    # Make injection test configs (mt_elmu_inj1.cfg ,mt_elmu_inj01.cfg, mt_elmu_inj001.cfg) from mt_elmu.cfg                         
    def injectionConfig(self, base_config):

        for c in [1, 0.1, 0.01]:
            lin = "1.928439080715179 1.176191270351410 0.788628906011581 0.760392010211944 0.487893760204315 0.411801621317863 0.355135291814804 0.196020007133484 0.143484711647034 0.103205502033234 0.066239800304174 0.020945655182004"
            quad = "0.7759491205215455 0.717217057943344 0.6687430143356325 0.907678037881851 0.804537534713745 0.94056236743927 1.174615204334259 0.943727970123291 0.980493575334549 1.0311167240142824 1.105755865573883 0.7312720119953156"
            sm = "1.7120839357376094 0.6714805960655215 0.3113219290971755 0.2136176899075505 0.09340336173772801 0.056681437417865 0.033143175765872 0.0122749744914475 0.0061793143395335 0.0029450053116304997 0.0011385518009775 0.000171846077137"

            measured = self.extract("measured =", base_config)

            lin_effects = [float(x) for x in lin.split()]
            quad_effects = [float(x) for x in quad.split()]
            sm_effects = [float(x) for x in sm.split()]

            measured_effects = [float(x) for x in measured.split()]

            n_bins = len(sm_effects)
            new_meas = []
            for i in range(n_bins):
                sm_effect = sm_effects[i]
                lin_effect = lin_effects[i]
                quad_effect = quad_effects[i]
                meas = measured_effects[i]
                
                scaled_lin_effect = lin_effect / sm_effect
                scaled_quad_effect = quad_effect / sm_effect
                
                result = meas * (1 + scaled_lin_effect * c + scaled_quad_effect * c * c )
                
                new_meas.append(result)
        

            meas_line = "measured = " + " ".join(f"{meas}" for meas in new_meas)
            
            c_str = str(c).replace('.', '')
            
            new_file_path = f"{self.config_dir}mt_elmu_inj{c_str}.cfg"
           
            with open(base_config, 'r') as infile, open(new_file_path, 'w') as outfile:
                for line in infile:
                    if line.strip().startswith("measured ="):
                        outfile.write(meas_line + "\n")
                    else:
                        outfile.write(line)
                        
    # Make scale PCA configs
    #   mt_elmu_scaleEnv_orig.cfg: envelope of original sources
    #   mt_elmu_scale_orig.cfg: with the 6 original sources 
    #   mt_elmu_scale{i}.cfg: with the i most sensitve eigenvector directions (i = 1,2,3,4,5,6)
    
    def scaleConfig(self, base_config):
        
        channel = base_config.split("mt_")[1].split(".cfg")[0]

        # Make the mt_elmu_scale{i}.cfg
        for i in range(1, 7):  
            new_file_path = f"{self.config_dir}mt_{channel}_scale{i}.cfg"
            with open(base_config, 'r') as infile, open(new_file_path, 'w') as outfile:
                for line in infile:
                    # Check for lines containing "{sm} mu" with a number
                    if "{sm} mu" in line:
                        # Extract the integer j after "mu"
                        parts = line.split()
                        for part in parts:
                            if part.startswith("mu"):
                                try:
                                    j = int(part[2:])  # Get the number after "mu"
                                    # Comment out the line if j <= i - 1
                                    if j <= i - 1:
                                        line = f"# {line}"
                                except ValueError:
                                    pass  # Skip parts without valid integer after "mu"
                    # Write the (possibly modified) line to the new file
                    outfile.write(line)
                    
                    
        # Make the mt_elmu_scale_orig.cfg
        scale_orig_path = f"{self.config_dir}mt_{channel}_scale_orig.cfg"
        with open(base_config, 'r') as infile, open(scale_orig_path, 'w') as outfile:
            j = 0
            for line in infile:
                # Check for lines containing "{sm} mu" with a number
                if "{sm} mu" in line:
                    line = self.scaleOrig[channel][j]
                    j+=1
                # Write the (possibly modified) line to the new file
                outfile.write(line)
                
        # Make the mt_elmu_scaleEnv_orig.cfg
        scale_env_path = f"{self.config_dir}mt_{channel}_scaleEnv_orig.cfg"
        with open(base_config, 'r') as infile, open(scale_env_path, 'w') as outfile:
            for line in infile:
                # Check for lines containing "{sm} mu" with a number
                if "{sm} mu0" in line:
                    line = self.scaleEnv[channel]
                elif "{sm} mu" in line:
                    continue
                # Write the (possibly modified) line to the new file
                outfile.write(line)
          
    # Make the mt_elmu_data.cfg, mt_el_data.cfg, and mt_mu_data.cfg                
    def dataConfig(self, base_config):
        
            channel = self.extract("name", base_config)
        
            print (channel)    
            
            meas_line = "measured = 1.730000 0.710000 0.334500 0.230250 0.102000 0.062100 0.035400 0.012270 0.006140 0.002991 0.001038 0.000164"
            if "elmu" in channel:
                meas_line = "measured = 1.730000 0.715000 0.338500 0.234000 0.103500 0.062800 0.035850 0.012630 0.006500 0.002907 0.001014 0.000148"
            elif "el" in channel:
                meas_line = "measured = 1.740000 0.710000 0.336500 0.232500 0.102750 0.062500 0.035700 0.012690 0.006660 0.002790 0.000972 0.000130"
            
            new_file_path = f"{self.config_dir}{channel}_data.cfg"
           
            with open(base_config, 'r') as infile, open(new_file_path, 'w') as outfile:
                for line in infile:
                    if line.strip().startswith("measured ="):
                        outfile.write(meas_line + "\n")
                    else:
                        outfile.write(line)

    # _____ Making running scripts ______    
    # Copy the scripts in /tempates/scripts/ to the script directory, replacing "name" in the scripts with the name variables
    #       main.sh - runs the the main `nominal` fit
    #       clipping.sh - runs the the clipping` fits
    #       doScalePca.sh - performs the scale pca, identofying the pca eignevectors
    #       injection.sh - runs the three injection tests
    #       scale_elmu.sh - runs the pca tests for elmu
    #       scale_mu.sh - runs the pca tests for mu
    #       scale_el.sh - runs the pca tests for el
    def makeScriptsDir(self):  
        
        for script in os.listdir(self.template_dir+"scripts"):
            template_path = os.path.join(self.template_dir+"scripts", script)
            destination_path = os.path.join(self.script_dir, script)
            
            with open(template_path, 'r') as infile, open(destination_path, 'w') as outfile:
                for line in infile:
                    # Check for lines containing "{sm} mu" with a number
                    if "name" in line:
                        line = line.replace("name", self.name)
        
                    # Write the (possibly modified) line to the new file
                    outfile.write(line)
                
            # Make the script executable
            os.chmod(destination_path, 0o755)
            print ("run script from eft-fun with ", destination_path.replace(self.basedir, "./"))

    # ____________________________    
    
        
                