from plottingUtils import Plotter
import ROOT 
import os

# Instantiate the Plotter class
plotter = Plotter()

# List of directories
directories = ["SherpaNominalEchannelWithCut"]

def xsExtractor(directories):

    base = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/W_MC/xsections_sherpa/Sherpa_systs/"
    
    dictionary = {}
    # Loop over each directory
    for direc in directories:
        # Write the directory name to the output file
        print(f"Directory: {direc}\n")
        
        # Get the full directory path
        currentdir = base + direc
        
        # Open the nominal file in the directory
        nominalfile = ROOT.TFile.Open(currentdir + "/run2_W_comb_sherpa.root")
        
        # Define the histogram name
        histname = "run2_W_comb_sherpa_highmtwSR_truth"
        print (nominalfile)
        
        # Get the histogram from the nominal file
        nominal_hist = nominalfile.Get(histname)
        
        if nominal_hist:
            print("Nominal file:\n")
            # Loop over each bin in the histogram and write the bin content to the output file
            for bin_idx in range(1, nominal_hist.GetNbinsX() + 1):
                bin_content = nominal_hist.GetBinContent(bin_idx)
                print(f"Bin {bin_idx}: {bin_content}\n")
        else:
            # Loop over all keys in the file

                    
            print("Nominal histogram not found.\n")

        # Close the nominal file
        nominalfile.Close()
        
        if direc not in dictionary:
            dictionary[direc] = {}

        # Now process other ROOT files in the directory
        for filename in os.listdir(currentdir):
            # Only process ROOT files
            if not filename.endswith(".root"):
                continue

            # Open the ROOT file
            rootfile = ROOT.TFile.Open(currentdir + "/" + filename)
            
            dictionary[direc][filename] = []

            # Get the same histogram from the file
            hist = rootfile.Get(histname)
            
            bincontent=[]
    
            
            if hist:
                print(f"\nProcessing file: {filename}\n")
                # Loop over each bin in the histogram and write the bin content to the output file
                for bin_idx in range(1, hist.GetNbinsX() + 1):
                    bin_content = hist.GetBinContent(bin_idx)
                    print(f"Bin {bin_idx}: {bin_content}\n")
                    bincontent.append(bin_content)
            else:
                print(f"Histogram not found in {filename}.\n")
                
            dictionary[direc][filename] = bincontent
            
            # Close the ROOT file
            rootfile.Close()
                
    return dictionary


# Run the functions
dictionary = xsExtractor(directories)

print (dictionary)

def diffPlotter(dictionary, directories):
    # Loop through each directory
    for direc in directories:
        # Filter files based on the naming pattern
        alphas_files = {k: v for k, v in dictionary[direc].items() if "alphas" in k}
        scale_files = {k: v for k, v in dictionary[direc].items() if "scaleMuR" in k}
        ew_files = {k: v for k, v in dictionary[direc].items() if "EW" in k}
        pdf_files = {k: v for k, v in dictionary[direc].items() if "PDF" in k or "nnlo" in k or "run2_W_comb_sherpa.root" in k}
        
        print (pdf_files)
        

        # Plot differences for each category
        plotDifferences(dictionary[direc], alphas_files, direc, "Alphas Differences")
        plotDifferences(dictionary[direc], scale_files, direc, "ScaleMuR Differences")
        plotDifferences(dictionary[direc], ew_files, direc, "EW Differences")
        plotDifferences(dictionary[direc], pdf_files, direc, "PDF Differences")

def plotDifferences(nominal_data, files_data, direc, plot_title):
    nominal_filename = "run2_W_comb_sherpa.root"  # Nominal file name
    
    print (plot_title)
    print (direc)
    
    labels = ["150-200", "200-250", "250-300", "300-350", "350-425", "425-500", "500-600", "600-750", "750-900", "900-1100", "1100-1400", "1400-2000", "2000-5000"]
        
    # Handle the special case for EW and Rescaled directories
    if "EW" in plot_title and "Rescaled" not in direc:
        nominal_filename = "run2_W_comb_sherpa_Sherpa_EXPASSEW.root"
        nominal_result = dictionary[direc][nominal_filename]  # Get nominal histogram from the corresponding Nominal directory
        
    if "PDF" in plot_title or "NNLO" in plot_title:
        nominal_filename = "run2_W_comb_sherpa_Sherpa_CT18nnlo.root"
        nominal_result = dictionary[direc][nominal_filename]
        
    else:
        # Use the nominal data from the current directory as usual
        if nominal_filename not in nominal_data:
            print(f"Nominal file not found in directory {direc}")
            return
        nominal_result = nominal_data[nominal_filename]  # Get the nominal bin contents

    n_bins = len(nominal_result)  # Number of bins from nominal

    # Prepare a canvas for plotting
    canvas = ROOT.TCanvas(f"canvas_{plot_title}", plot_title, 800, 600)
    canvas.SetBottomMargin(0.2)
    canvas.SetLeftMargin(0.2)
    canvas.SetRightMargin(0.1)

    # Create an empty list to store histograms
    histograms = []

    # Style settings for the plot
    colors = [ROOT.kBlue, ROOT.kRed, ROOT.kGreen, ROOT.kMagenta, ROOT.kYellow, ]  # Set colors for each file type
    color_idx = 0

    # Set y-axis ranges based on the plot title
    y_min, y_max = -20, 20  # Default range
    if "PDF" in plot_title or "NNLO" in plot_title:
        y_min, y_max = -5, 20
    elif "EW" in plot_title:
        y_min, y_max = -5, 5
    elif "ScaleMuR" in plot_title:
        y_min, y_max = -10, 25
    elif "Alphas" in plot_title:
        y_min, y_max = -5, 5

    # Loop over the files in files_data to compute and plot differences
    for filename, bincontent in files_data.items():
        if "CT18" in filename:
            continue
        
        if len(bincontent) != n_bins:
            print(f"File {filename} has a different number of bins than the nominal file.")
            continue

        # Create a histogram for the file differences
        hist_diff = ROOT.TH1F(f"hist_diff_{filename}", plot_title, n_bins, 0, n_bins)

        for i in range(n_bins):
            # Calculate percentage difference relative to the nominal result
            percentage_diff = (bincontent[i] - nominal_result[i]) / nominal_result[i] * 100 if nominal_result[i] != 0 else 0
            hist_diff.SetBinContent(i + 1, percentage_diff)

        # Style the histogram
        hist_diff.SetLineColor(color_idx+1)
        hist_diff.SetLineWidth(2)
        hist_diff.SetStats(0)

        # Add the histogram to the list for legend handling later
        histograms.append(hist_diff)
        color_idx += 1

    # Set axis titles and custom bin labels
    if histograms:
        histograms[0].GetXaxis().SetTitle("mT [GeV]")
        histograms[0].GetYaxis().SetTitle("#frac{#sigma - #sigma_{nominal}}{#sigma_{nominal}}  [%]")
        histograms[0].GetXaxis().SetTitleOffset(2)
        histograms[0].GetXaxis().SetLabelOffset(0.01)
        
        histograms[0].GetXaxis().SetTitleSize(0.04)
        histograms[0].GetYaxis().SetTitleSize(0.04)
        histograms[0].GetXaxis().SetLabelSize(0.04)
        histograms[0].GetYaxis().SetTitleSize(0.04)

        # Set y-axis range based on plot type
        histograms[0].SetMaximum(y_max)
        histograms[0].SetMinimum(y_min)
        
        # Set custom bin labels for the x-axis
        for i in range(1, n_bins + 1):
            histograms[0].GetXaxis().SetBinLabel(i, labels[i-1])

        # Draw the histograms on the same canvas
        histograms[0].Draw("HIST")
        for hist in histograms[1:]:
            hist.Draw("HIST SAME")

        # Add a dashed line at y=0 for reference
        line = ROOT.TLine(0, 0, n_bins, 0)
        line.SetLineStyle(ROOT.kDashed)
        line.SetLineColor(ROOT.kBlack)
        line.Draw()

        y_leg = 0.8
        x_leg = 0.7
        if "ScaleMuR" in plot_title:
            y_leg = 0.7
            x_leg = 0.65
        
        # Create a legend for the histograms
        legend = ROOT.TLegend(x_leg, y_leg, 0.9, 0.92)
        legend.SetTextSize(0.03)
        legend.SetBorderSize(0)
        legend.SetFillStyle(0)

        for hist in histograms:
            legname = hist.GetName().replace("hist_diff_run2_W_comb_sherpa_Sherpa_", "").replace(".root", "")
            if hist.GetName() == "hist_diff_run2_W_comb_sherpa.root":
                legname = "NNPDF30"
            legend.AddEntry(hist, legname, "l")

        legend.Draw()
        
        mc = "Sherpa2.2.11"
        channel = r"pp \rightarrow e^{\pm} \nu"
        plotter.ATLASLabel(0.25,0.88,"Internal")
        plotter.myText(0.25, 0.83, 1, 0.042, mc)
        plotter.myText(0.25, 0.78, 1, 0.042, channel)


        # Update and save the canvas
        canvas.Update()
        canvas.SaveAs(plotter.outdir+f"{direc}_{plot_title.replace(' ', '_')}.pdf")
        
def uncComputer(dictionary, directories):
    # Loop through each directory
    for direc in directories:
        # Filter files based on the naming pattern
        alphas_files = {k: v for k, v in dictionary[direc].items() if "alphas" in k}
        scale_files = {k: v for k, v in dictionary[direc].items() if "scaleMuR" in k}
        ew_files = {k: v for k, v in dictionary[direc].items() if "EW" in k}
        pdf_files = {k: v for k, v in dictionary[direc].items() if "PDF" in k or "nnlo" in k or "run2_W_comb_sherpa.root" in k}
        

        # Plot differences for each category
        computeUncertainties(dictionary[direc], alphas_files, direc, "Alphas Differences")
        computeUncertainties_indiv(dictionary[direc], scale_files, direc, "ScaleMuR Differences")
        computeUncertainties(dictionary[direc], ew_files, direc, "EW Differences")
        print ("PDF Uncertainties")
        computeUncertainties_indiv(dictionary[direc], pdf_files, direc, "PDF Differences")

def computeUncertainties(nominal_data, files_data, direc, plot_title):
    
    if "SherpaNominalEchannelWithCut" in direc:
        nominal_filename = "run2_W_comb_sherpa.root"  # Nominal file name
        
        # Handle the special case for EW and Rescaled directories
        if "EW" in plot_title and "Rescaled" not in direc:
            nominal_filename = "run2_W_comb_sherpa_Sherpa_EXPASSEW.root"
            nominal_result = dictionary[direc][nominal_filename]  # Get nominal histogram from the corresponding Nominal directory
            print (nominal_filename)
            print ("nominal_result_el: ",  " ".join(f"{uncertainty/140000:.8f}" for uncertainty in nominal_result))
        else:
            # Use the nominal data from the current directory as usual
            if nominal_filename not in nominal_data:
                print(f"Nominal file not found in directory {direc}")
                return
            nominal_result = nominal_data[nominal_filename]  # Get the nominal bin contents

        n_bins = len(nominal_result)  # Number of bins from nominal

        
        # Initialize lists to store the uncertainties for each bin
        uncertainties = [0] * n_bins  # This will store the final uncertainties for each bin


        # Loop over the files in files_data to compute differences
        bin_differences = [[] for _ in range(n_bins)]  # A list of lists to store bin-wise differences for all files

        for filename, bincontent in files_data.items():
            if len(bincontent) != n_bins:
                print(f"File {filename} has a different number of bins than the nominal file.")
                continue

            # Calculate differences relative to the nominal result
            for i in range(n_bins):
                percentage_diff = (bincontent[i] - nominal_result[i]) / nominal_result[i] if nominal_result[i] != 0 else 0
                bin_differences[i].append(percentage_diff)  # Store the difference for each bin

        # Compute uncertainties based on the plot title
        for i in range(n_bins):
            if "ScaleMuR" in plot_title or "PDF" in plot_title or "NNLO" in plot_title or "EW" in plot_title:
                # Envelope method: find the maximum and minimum differences for each bin
                max_diff = max(bin_differences[i])
                min_diff = min(bin_differences[i])
                uncertainties[i] = max(abs(max_diff), abs(min_diff))  # The envelope is the max of absolute values of min and max
            
            elif "Alphas" in plot_title:
                # Take the average of the absolute values of the differences for each bin
                abs_diffs = [abs(diff) for diff in bin_differences[i]]
                uncertainties[i] = sum(abs_diffs) / len(abs_diffs) if len(abs_diffs) > 0 else 0

        # Print out the uncertainties for each bin
        print(f"Uncertainties for {direc}_{plot_title.replace(' ', '_')}:")
        print(" ".join(f"{uncertainty:.6f}" for uncertainty in uncertainties))
        
        return uncertainties
    
    else:
        return 0

def computeUncertainties_indiv(nominal_data, files_data, direc, plot_title):
    

    
    if "SherpaNominalEchannelWithCut" in direc:
        nominal_filename = "run2_W_comb_sherpa.root"  # Nominal file name
        
        if "PDF" in plot_title or "NNLO" in plot_title:
            nominal_filename = "run2_W_comb_sherpa_Sherpa_CT18nnlo.root"
    
    
        if nominal_filename not in nominal_data:
            print(f"Nominal file not found in directory {direc}")
            return
        nominal_result = nominal_data[nominal_filename]  # Get the nominal bin contents
        
        print (nominal_filename)
        print ("nominal_result_el: ",  " ".join(f"{uncertainty/140000:.8f}" for uncertainty in nominal_result))

        n_bins = len(nominal_result)  # Number of bins from nominal
        
        # Initialize lists to store the uncertainties for each bin
        #uncertainties = [0] * n_bins  # This will store the final uncertainties for each bin


        # Loop over the files in files_data to compute difference

        j = 0
        for filename, bincontent in files_data.items():
   
        
            name = filename.replace("run2_W_comb_sherpa_Sherpa_", "").replace(".root", "")
            j +=1 
            bin_differences = []
            if len(bincontent) != n_bins:
                print(f"File {filename} has a different number of bins than the nominal file.")
                continue

            # Calculate differences relative to the nominal result
            for i in range(n_bins):
                percentage_diff = (bincontent[i] - nominal_result[i])/ nominal_result[i] if nominal_result[i] != 0 else 0
                if i > 0:
                    bin_differences.append(percentage_diff)  # Store the difference for each bin
                
            print("{"+"sm"+"} " +f"{name}"+" = {rel lin keepnorm} " + " ".join(f"{uncertainty:.6f}" for uncertainty in bin_differences))
    
    return 0 
# Call the function
diffPlotter(dictionary, directories)
#uncComputer(dictionary, directories)



