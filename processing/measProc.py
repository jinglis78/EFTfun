import re
import ROOT

# __How to use__
# Copy and paste the following tables into overleaf and then copy and paste the tables from there

'''
	e^±: /eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/paper/ANA-STDM-2018-41-INT1/figures/new/echanNoBadJetVeto_24072024/Chapter12/Tables/UnfoldedSysTable_niter2_highmtwSR_reco.tex
	μ^±: /eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/paper/ANA-STDM-2018-41-INT1/figures/UnfoldedResults/UnfoldedSysTable_niter2_highermtw_reco.tex
	l^±: /eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/paper/ANA-STDM-2018-41-INT1/figures/new/echanNoBadJetVeto_24072024/Chapter12/CombinationTables/lep_orthogonal_1D_plusminus.tex
'''

# Copy and paste the tables from the overleaf pdf to the elec.txt, muon.txt, and comb.txt text files. 
# Make sure to remove the "Total systematic uncertainty" line
# The script can either extract the cross section or outputs the elec_uncs.cfg, muon_uncs.cfg, and comb_uncs.cfg
# ______________

def getXs(filename): 
    numbers = []
    bin_widths = [50, 50, 50, 75, 75, 100, 150, 150, 200, 300, 600, 3000]

    # Open the file and read it line by line
    with open(filename, 'r') as file:
        for line in file:
            # Check if the line contains the marker "[pb/GeV]"
            if "[pb/GeV]" in line:
                # Use a regular expression to extract all numbers, including those in scientific notation
                matches = re.findall(r'[\d.]+(?:\s*×\s*10[−\-]?\d+)?', line)
                
                # Convert matches to a clean, uniform numerical format
                for i,match in enumerate(matches):
                    # Handle the scientific notation manually
                    if "×" in match:
                        base, exponent = match.split("×")
                        base = float(base.strip())
                        exponent = float(exponent.strip().replace("10", "").replace("−", "-"))  # Handle negative exponents
                        numbers.append(base * 10**exponent *  bin_widths[i])
                    else:
                        # Regular numbers
                        numbers.append(float(match))
                
                break  # Stop after finding the line

    return numbers


def getUncertainties(filename): 
    
    output_file = filename.replace(".txt", "_uncs.cfg")
    
    bin_widths = [50, 50, 50, 75, 75, 100, 150, 150, 200, 300, 600, 3000]

    with open(output_file, 'w') as outfile:
        # Open the file and read it line by line
        #print ("Processing: ", filename)
        with open(filename, 'r') as file:
            extract = False
            prev_nums = []
            prev_label = ""
            for line in file:
                # Check if the line contains the marker "[pb/GeV]"
                if "[pb/GeV]" in line:
                    extract = True
                    continue
            
                if extract and "Corr. to dressed" not in line:
                    
                    # Match lines starting with the label and followed by numerical values
                    match = re.match(r"([\w\s.*+−±∓]+)\s+(([-+]?[\d.]+[Ee]?[−+]?\d*|\S)\s*)+", line)

                    if match:
                        # Extract the label and the values
                        label = "".join(line.split(" ")[:-12])
                        #print (label)
                        
                        if "%" in label:
                            label = label.replace("%", "percent")
                        
                        if "W→τν" in label:
                            label = label.replace("W→τν", "Wtaunu")
                            
                        if "Z+Jet" in label:
                            label = label.replace("Z+Jet", "ZplusJet")
                            
                        numbers = line.split(" ")[-12:]
                        
                        #print (numbers)
                  
                        # Convert values to relative uncertainties if required
                        processed_values = []
                        
                        if "2*" in label:
                            prev_label = label.replace("2*","")
                            prev_nums = []
                            for num in numbers:
                               
                                if num.startswith('+'):
                                    num = float(num.replace('+', '').strip())
                                    if num == 0.0:
                                        num = 0.01
                                    processed_values.append(f'+{float(num)/ 100:.4f}')
                                elif num.startswith('−'):
                                    num = float(num.replace('−', '').strip())
                                    if num == 0.0:
                                        num = 0.01
                                    processed_values.append(f'-{float(num)/ 100:.4f}')
                                else:
                                    if num == 0.0:
                                        num = 0.01
                                    processed_values.append(f'+{float(num)/ 100:.4f}')
                            prev_nums = processed_values
                            
                        
                        elif label != "":
                            for num in numbers:
                                if '±' in num:
                                    base_value = float(num.replace('±', '').strip())
                                    if base_value == 0.0:
                                        base_value = 0.01
                                    processed_values.append(f'{base_value/ 100:.4f}')
                                elif '∓' in num:
                                    base_value = float(num.replace('∓', '').strip())
                                    if base_value == 0.0:
                                        base_value = 0.01
                                    processed_values.append(f'-{base_value/ 100:.4f}')
                                elif num.startswith('+'):
                                    num = float(num.replace('+', '').strip())
                                    if num == 0.0:
                                        num = 0.01
                                    processed_values.append(f'{float(num)/ 100:.4f}')
                                elif num.startswith('−'):
                                    num = float(num.replace('−', '').strip())
                                    if num == 0.0:
                                        num = 0.01
                                    processed_values.append(f'-{float(num)/ 100:.4f}')
                                else:
                                    if num == 0.0:
                                        num = 0.01
                                    processed_values.append(f'{float(num)/ 100:.4f}')
                            # Format the output line
                            if "stat" in label or "STAT" in label or "Stat" in label:
                                formatted_line = f"{label}_meas = {{rel uncorr}} " + " ".join(processed_values) + '\n'
                            else:
                                formatted_line = f"{label}_meas = {{rel corr np}} " + " ".join(processed_values) + '\n'
                            outfile.write(formatted_line)
                        
                                    
                        else:
                            values = []
                            #print("label is: ", label)
                            for num in numbers:
                                if num.startswith('+'):
                                    num = float(num.replace('+', '').strip())
                                    if num == 0.0:
                                        num = 0.01
                                    values.append(f'+{float(num)/ 100:.4f}')
                                elif num.startswith('−'):
                                    num = float(num.replace('−', '').strip())
                                    if num == 0.0:
                                        num = 0.01
                                    values.append(f'-{float(num)/ 100:.4f}')
                                else:
                                    if num == 0.0:
                                        num = 0.01
                                    values.append(f'+{float(num)/ 100:.4f}')
                            #print ("prev_nums: ", prev_nums)
                            #print ("values: ", values)
                            
                            #for i,j in zip(prev_nums, values):
                            #    processed_values.append(str(i)+","+str(j))
                            
                            for i,j in zip(prev_nums, values):
                                #processed_values.append(str(i)+","+str(j))
                                val = (float(i) - float(j))/2
                                processed_values.append(f'{float(val):.4f}')
                                
                            # Format the output line
                            formatted_line = f"{prev_label}_meas = {{rel corr np}} " + " ".join(processed_values) + '\n'
                            #print ("formatted_line: ", formatted_line)
                            outfile.write(formatted_line)
                        
                
                        
                      
                        #print (processed_values)
                        
    
                        
    return

base_dir = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/eft_fun_top/eft-fun/processing/measUncs/"

#base_dir = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/eft_fun_top/eft-fun/processing/measUncs_pm/"

dyturbo = "1.69082567 0.69920597 0.33177561 0.22998013 0.10180933 0.06132773 0.03539599 0.01294416 0.00641552 0.00294683 0.00109880 0.00016799".split()

file_list = {"elec.txt", "muon.txt", "comb.txt"}
#file_list = {"l_plus.txt", "l_minus.txt"}

for file in file_list:
    xs = getXs(base_dir+file)
    print (file)
    ratios = [float(a) / float(b) for a, b in zip(xs, dyturbo) if b != 0]
    average_ratio = sum(ratios) / len(ratios) if ratios else None
    print ("ratio: ", average_ratio)
    print ("measured = " + " ".join(f"{num:.6f}" for num in xs))   
    getUncertainties(base_dir+file)