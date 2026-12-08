from plottingUtils import Plotter
import ROOT 
import os, math

# Instantiate the Plotter class
plotter = Plotter()

# Either minus, plus, or channel (channel for comb)
stringtolookfor = "minus"

histCols = [1,2,3,4,5,6,7,8,9,20,30,40,38,41,46,29,16]

# Function to get the cross section from each ROOT file
def getXs(direc):
    """
    Extracts cross-section values from ROOT files in the specified directory.
    
    Args:
        direc (str): Path to the directory containing ROOT files.

    Returns:
        dict: A dictionary where keys are file-specific identifiers, and values are lists of bin contents.
    """
    xs = {}  # Dictionary to store results

    # Iterate over all files in the directory
    for filename in os.listdir(direc):
        if filename.endswith(".root"):
            # Extract the name identifier from the filename
            string = "DYTurboEWuta_"
            if "multiuta" in filename:
                string = "DYTurboEWmultiuta_"
            name = filename.replace(string, "").replace(".root", "")
            if "multiuta" in filename:
                name = "CT18NNLO_multi"
            

            # Open the ROOT file
            filepath = os.path.join(direc, filename)
            root_file = ROOT.TFile.Open(filepath)
            if not root_file or root_file.IsZombie():
                print(f"Error: Cannot open {filepath}")
                continue

            # Loop over histograms in the ROOT file
            values = []  # List to store bin contents
            for key in root_file.GetListOfKeys():
                obj = key.ReadObj()
                if isinstance(obj, ROOT.TH1):  # Check if the object is a histogram
                    histname = obj.GetName()  
                    if "central" not in histname and "highmtwSR_truth" in histname: 
                        # Get bin contents from the histogram
                        for bin_idx in range(2, obj.GetNbinsX() + 1):  
                            values.append(obj.GetBinContent(bin_idx)/140000.)
            
            root_file.Close()  # Close the ROOT file

            # Store the extracted values in the dictionary
            if values:
                xs[name] = values

    return xs


# Function to get the difference in cross-section with respect to the nominal
def getDiff(xs, nominal):
    """
    Args:
        xs: A dictionary where keys are file-specific identifiers, and values are lists of bin contents.
        nominal: The name of the key which represents the nominal cross-section.

    Returns:
        diffs: A dictionary where keys are file-specific identifiers, and values are lists of cross-section differences.
    """
    diffs = {}

    # Get the nominal cross-section values
    nom_xs = xs[nominal]

    # Iterate over all cross-sections in the dictionary
    for key, values in xs.items():
        if "CT18NNLO-1-1-set-" in key:
            diff = [(v - n)/n for v, n in zip(values, xs["CT18NNLO-1-1-set-0"])]
 
            diffs[key] = diff
        elif key != nominal:
            # Calculate the difference for each bin
            diff = [(v - n)/n for v, n in zip(values, nom_xs)]
            # Store the differences in the dictionary
            diffs[key] = diff

    return diffs

# Function to get the average of differences in cross-section with respect to the nominal
def getAverage(diffs, name):
    """
    Args:
        diffs: A dictionary where keys are file-specific identifiers, and values are lists of cross-section differences.
        name: The name of the key to use for the average.

    Returns:
        average: A dictionary with a single entry. The key is "name" and the value is a list representing the average.
    """
    # Get the number of bins from the first entry in diffs
    num_bins = len(next(iter(diffs.values())))

    # Initialize sums for each bin
    sums = [0] * num_bins
    num_variations = len(diffs)

    # Sum the values for each bin across all variations
    for values in diffs.values():
        for i, value in enumerate(values):
            sums[i] += abs(value)

    # Calculate the average for each bin
    averages = [s / num_variations for s in sums]

    # Return the result as a dictionary
    return {name: averages}

# Function to get the envelope of differences in cross-section with respect to the nominal
def getEnvelope(diffs, name):
    """
    Args:
        diffs: A dictionary where keys are file-specific identifiers, and values are lists of cross-section differences.
        name: The name of the key to use for the envelope.

    Returns:
        envelope: A dictionary with a single entry. The key is "name" and the value is a list representing the envelope.
    """
    # Get the number of bins from the first entry in diffs
    num_bins = len(next(iter(diffs.values())))

    max_values = [float("-inf")] * num_bins

    # Loop through all variations to find min and max for each bin
    for key, values in diffs.items():
        for i, value in enumerate(values):
            max_values[i] = max(max_values[i], abs(value))

    # Combine the min and max values to create the envelope
    envelope = [max_val for max_val in max_values]

    # Return the result as a dictionary
    return {name: envelope}



# Print a list of uncertainties
def printDiff(uncs):
    for key, values in uncs.items():
        print("{"+"sm"+"} " +f"{key}"+" = {rel lin keepnorm} " + " ".join(f"{uncertainty:.8f}" for uncertainty in values))
    print('\n')
    
def plotDifferences(dictionary, plot_title):
    
    nominal_result = dictionary["CT18NNLO"] if plot_title != "PDF" else dictionary["CT18NNLO-1-1-set-0"] 
    
    #nominal_result = dictionary["CT18NNLO"] 
    
    
    # For the PDF differences, then difference wrt member=0 eigenvector

    
    labels = ["200-250", "250-300", "300-350", "350-425", "425-500", "500-600", "600-750", "750-900", "900-1100", "1100-1400", "1400-2000", "2000-5000"]
  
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
    if "PDF" in plot_title:
        y_min, y_max = -15, 30
    elif "EW" in plot_title:
        y_min, y_max = -10, 10
    elif "Scale" in plot_title:
        y_min, y_max = -2, 6
    elif "Alphas" in plot_title:
        y_min, y_max = -3, 3

    for name, bincontent in dictionary.items():
        
        if name == "CT18NNLO":
            continue
        
        if "qudrat" in name or "set-0" in name:
            continue
        
        if len(bincontent) != n_bins:
            print(f"Key {name} has a different number of bins than the nominal file.")
            continue

        # Create a histogram for the file differences
        hist_diff = ROOT.TH1F(f"hist_diff_{name}", plot_title, n_bins, 0, n_bins)

        for i in range(n_bins):
            # Calculate percentage difference relative to the nominal result
            percentage_diff = (bincontent[i] - nominal_result[i]) / nominal_result[i] * 100 if nominal_result[i] != 0 else 0
            hist_diff.SetBinContent(i + 1, percentage_diff)

        #hist_diff.SetLineColor(histCols[color_idx])
        hist_diff.SetLineWidth(2)
        hist_diff.SetStats(0)

        # Add the histogram to the list for legend handling later
        histograms.append(hist_diff)
        print(color_idx+1, hist_diff)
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
        if "Scale" in plot_title:
            y_leg = 0.7
            x_leg = 0.65
        if "PDF" in plot_title:
            y_leg = 0.6
            x_leg = 0.55
        if "EW" in plot_title:
            y_leg = 0.8
            x_leg = 0.65

        # Create a legend for the histograms
        legend = ROOT.TLegend(x_leg, y_leg, 0.9, 0.92)
        legend.SetTextSize(0.03)
        legend.SetBorderSize(0)
        legend.SetFillStyle(0)

        for hist in histograms:
            legname = hist.GetName().replace("hist_diff_", "").replace(".root", "")
            if plot_title == "EW":
                legname = "Multiplicative"
            if plot_title == "Scale":
                if "CT18NNLO-" in legname:
                    legname = legname.replace("CT18NNLO-", "muR").replace("-", "_muF")
                if "Envelope" in legname:
                    legname = legname.replace("CT18NNLO", "")
            if plot_title == "PDF":
                if "_as118" in legname:
                    legname = legname.replace("_as118", "")
                elif "_as_01180" in legname:
                    legname = legname.replace("_as_01180", "")
                elif "_as_0118" in legname:
                    legname = legname.replace("_as_0118", "")
                elif "CT18NNLO_-1-1-set-1_" in legname:
                    legname = legname.replace("CT18NNLO_-1-1-set-1_", "")
            if plot_title == "Alphas":
                    legname = legname.replace("CT18NNLO_", "").replace("-alphas","")
                    
            legend.AddEntry(hist, legname, "l")

        legend.Draw()
        
        mc = "DYTurbo"
        channel = r"pp \rightarrow l^{\pm} \nu"
        
    
            
            
        plotter.ATLASLabel(0.25,0.88,"Internal")
        plotter.myText(0.25, 0.83, 1, 0.042, mc)
        plotter.myText(0.25, 0.78, 1, 0.042, channel)


        # Update and save the canvas
        canvas.Update()
        canvas.SaveAs(plotter.outdir+"DYTurbo_"+f"{plot_title.replace(' ', '_')}.pdf")
        
def plotUnc(dictionary, plot_title):

    
    labels = ["200-250", "250-300", "300-350", "350-425", "425-500", "500-600", "600-750", "750-900", "900-1100", "1100-1400", "1400-2000", "2000-5000"]
  
    n_bins = 12  # Number of bins from nominal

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
    if "PDF" in plot_title:
        y_min, y_max = -20, 30
    elif "EW" in plot_title:
        y_min, y_max = -10, 10
    elif "Scale" in plot_title:
        y_min, y_max = -2, 6
    elif "Alphas" in plot_title:
        y_min, y_max = -3, 3

    for name, bincontent in dictionary.items():
        
        if len(bincontent) != n_bins:
            print(f"Key {name} has a different number of bins than the nominal file.")
            continue

        # Create a histogram for the file differences
        hist_diff = ROOT.TH1F(f"{name}", plot_title, n_bins, 0, n_bins)
        
        
        # Initialize lists for up and down variations
        up_variations = []
        down_variations = []

        # Iterate through bincontent
        for content in bincontent:
            content = str(content)
            if "," in content:  # Check for comma-separated values
                # Split by the comma and convert to floats
                up, down = map(float, content.split(","))
                # Append to respective lists
                up_variations.append(up)
                down_variations.append(down)
            else: 
                up_variations.append(content)

        for i in range(n_bins):
            # Calculate percentage difference relative to the nominal result
            percentage_diff = (float(up_variations[i]))* 100 
            
       
            hist_diff.SetBinContent(i + 1, percentage_diff)
            
    
        # Style the histogram
        #hist_diff.SetLineColor(histCols[color_idx])
        hist_diff.SetLineWidth(2)
        hist_diff.SetStats(0)

        # Add the histogram to the list for legend handling later
        histograms.append(hist_diff)
        
        
        if down_variations != []:
            hist_down = ROOT.TH1F(f"{name}", plot_title, n_bins, 0, n_bins)
            for i in range(n_bins):
                # Calculate percentage difference relative to the nominal result
                percentage_diff = (down_variations[i])* 100 
                
    
                    
                hist_down.SetBinContent(i + 1, percentage_diff)
                
            # Style the histogram
            hist_down.SetLineColor(color_idx+1)
            hist_down.SetLineWidth(2)
            hist_down.SetStats(0)

            # Add the histogram to the list for legend handling later
            histograms.append(hist_down)
                        
        color_idx += 1
            


    # Set axis titles and custom bin labels
    if histograms:
        histograms[0].GetXaxis().SetTitle("mT [GeV]")
        histograms[0].GetYaxis().SetTitle("Uncertainty [%]")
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
        if "Scale" in plot_title:
            y_leg = 0.7
            x_leg = 0.65
        if "PDF" in plot_title:
            y_leg = 0.6
            x_leg = 0.55
        if "EW" in plot_title:
            y_leg = 0.8
            x_leg = 0.65

        # Create a legend for the histograms
        legend = ROOT.TLegend(x_leg, y_leg, 0.9, 0.92)
        legend.SetTextSize(0.03)
        legend.SetBorderSize(0)
        legend.SetFillStyle(0)

        name = ""
        for hist in histograms:
            legname = hist.GetName()
            if legname != name:
                legend.AddEntry(hist, legname, "l")
            name =legname 

        legend.Draw()
        
        mc = "DYTurbo"
        channel = r"pp \rightarrow l^{\pm} \nu"
        plotter.ATLASLabel(0.25,0.88,"Internal")
        plotter.myText(0.25, 0.83, 1, 0.042, mc)
        plotter.myText(0.25, 0.78, 1, 0.042, channel)


        # Update and save the canvas
        canvas.Update()
        canvas.SaveAs(plotter.outdir+"DYTurbo_"+f"{plot_title.replace(' ', '_')}.pdf")
        

def calculate_relative_uncertainty(file1_path, file2_path):
    # Open the ROOT files
    file1 = ROOT.TFile.Open(file1_path)
    file2 = ROOT.TFile.Open(file2_path)

    if not file1 or file1.IsZombie() or not file2 or file2.IsZombie():
        print("Error opening ROOT files.")
        return None

    # Retrieve histograms with "highmtwSR" and "minus" in their names
    hist_minus_file1 = file1.Get("DYTurboEWuta_CT18NNLO_highmtwSR_truth_central_ele_minus")
    hist_minus_file2 = file2.Get("DYTurboEWuta_CT18NNLO_highmtwSR_truth_central_ele_minus")
    
    # Retrieve histograms with "highmtwSR" and "plus" in their names
    hist_plus_file1 = file1.Get("DYTurboEWuta_CT18NNLO_highmtwSR_truth_central_ele_plus")
    hist_plus_file2 = file2.Get("DYTurboEWuta_CT18NNLO_highmtwSR_truth_central_ele_plus")

    # Check that histograms were successfully retrieved
    if not hist_minus_file1 or not hist_minus_file2 or not hist_plus_file1 or not hist_plus_file2:
        print("Error retrieving histograms.")
        return None

    # Clone histograms to store relative uncertainties
    rel_unc_minus = hist_minus_file1.Clone("rel_unc_minus")
    rel_unc_plus = hist_plus_file1.Clone("rel_unc_plus")
    total_uncertainty = hist_minus_file1.Clone("total_uncertainty")
    total_uncertainty.Reset()

    # Calculate relative uncertainties for "minus" and "plus"
    for bin_idx in range(1, hist_minus_file1.GetNbinsX() + 1):
        content_file1_minus = hist_minus_file1.GetBinContent(bin_idx)
        content_file2_minus = hist_minus_file2.GetBinContent(bin_idx)
        content_file1_plus = hist_plus_file1.GetBinContent(bin_idx)
        content_file2_plus = hist_plus_file2.GetBinContent(bin_idx)
        
        rel_unc_minus.SetBinContent(bin_idx, 0)
        rel_unc_plus.SetBinContent(bin_idx, 0)

        if content_file2_minus != 0:
            rel_diff_minus = (content_file1_minus - content_file2_minus) / content_file2_minus
            rel_unc_minus.SetBinContent(bin_idx, rel_diff_minus)
        else:
            rel_diff_minus = 0

        if content_file2_plus != 0:
            rel_diff_plus = (content_file1_plus - content_file2_plus) / content_file2_plus
            rel_unc_plus.SetBinContent(bin_idx, rel_diff_plus)
        else:
            rel_diff_plus = 0

        # Combine in quadrature
        total_unc = math.sqrt(rel_diff_minus**2 + rel_diff_plus**2)
        total_uncertainty.SetBinContent(bin_idx, total_unc)
        
    uncs = []
    for bin_idx in range(1, total_uncertainty.GetNbinsX() + 1):
        uncs.append(total_uncertainty.GetBinContent(bin_idx))
        
    print (" ".join(f"{j:.5f}" for j in uncs))

    # Save results to a new ROOT file
    output_file = ROOT.TFile("relative_uncertainty.root", "RECREATE")
    rel_unc_minus.Write("rel_unc_minus")
    rel_unc_plus.Write("rel_unc_plus")
    total_uncertainty.Write("total_uncertainty")
    output_file.Close()

    # Close the input files
    file1.Close()
    file2.Close()

    print("Relative uncertainties calculated and saved to relative_uncertainty.root")
    return total_uncertainty


# ____ Make the dictionary of xs's and differences wrt nominal _____
pdf_direc = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/W_MC/DYTurbo/DYTurboNew"
xs = getXs(pdf_direc)
'''
for i in xs:
    print (i+"\t"+" ".join(f"{j:.8f}" for j in xs[i]))
'''
nominal = "CT18NNLO"
diffs = getDiff(xs, nominal)
# ______________________________________

calculate_relative_uncertainty(pdf_direc + "/DYTurboEWuta_CT18NNLO-1-1-set-0.root", pdf_direc +"/DYTurboEWuta_CT18NNLO.root")


# _____ Plot the raw differences wrt nominal _____
alphas = {}
scale = {}
ew = {}
pdf = {}
pdf_diffs = {}
pdf_sums = {}
quadsum = [0] * 12

for i in xs:
    # __scale__
    if "CT18NNLO-" in i and "set" not in i:
        scale[i] = xs[i]
    # __alphas__
    elif "alphas" in i:
        alphas[i] = xs[i]
    # __ew___
    elif "multi" in i:
        ew[i] = xs[i]
    # __pdf___
    elif "CT18NNLO-1-1-set-" in i:
        sum_diff = 0
        
        for j in diffs[i]:
            sum_diff += j**2
        sum_diff = math.sqrt(sum_diff)
        if sum_diff > 0.0 or "qudrat" in i:
            pdf[i] = xs[i]
            pdf_sums[i] = sum_diff
            print (i, sum_diff)
        else:
            # produce the quadratic sum of other source
            #print (diffs[i])
            for k,val in enumerate(quadsum):
                quadsum[k] = val + diffs[i][k]*diffs[i][k]


for k,val in enumerate(quadsum):
    quadsum[k] = math.sqrt(quadsum[k])
#print (quadsum)
print("{sm} quadsum_rest = {rel lin keepnorm} "+ " ".join(f"{j:.8f}" for j in quadsum))


quadsum_up = [0] * 12
quadsum_down = [0] * 12
for i in xs:
    if "CT18NNLO-1-1-set-" in i and "-set-0" not in i:
        
        for j,val in enumerate(diffs[i]):
            if val > 0:
                quadsum_up[j] += val*val
            elif val < 0:
                quadsum_down[j] -= val*val
            
for k,val in enumerate(quadsum_up):
    quadsum_up[k] = math.sqrt(quadsum_up[k])
    quadsum_down[k] = -math.sqrt(-quadsum_down[k])
    
print("{sm} quadsum_up = {rel lin keepnorm} "+ " ".join(f"{j:.8f}" for j in quadsum_up))
print("{sm} quadsum_down = {rel lin keepnorm} "+ " ".join(f"{j:.8f}" for j in quadsum_down))



#print ("quad_env: ", " ".join(max(abs(a),abs(b)) for a,b in zip(diffs["CT18NNLO__ev1_qudrat_sum_down"], diffs["CT18NNLO__ev1_qudrat_sum_up"])) )
            
'''
elif "NNPDF" in i or "MSHT" in i or "CT18qed" in i or "CT14nnlo" in i or "ATLASpdf21" in i:
    pdf[i] = xs[i]
'''
# For pdf variations, don't want to plot all 59. Instead get highest e.g 12

    
# Sorting the dictionary by the sum_diff values
sorted_pdf_sums = dict(sorted(pdf_sums.items(), key=lambda item: item[1], reverse=True))



ew[nominal] = xs[nominal]
scale[nominal] = xs[nominal]
alphas[nominal] = xs[nominal]
pdf["CT18NNLO-1-1-set-0"] = xs["CT18NNLO-1-1-set-0"]
#pdf[nominal] = xs[nominal]

plotDifferences(alphas, "Alphas")
plotDifferences(pdf, "PDF")
plotDifferences(scale, "Scale")
plotDifferences(ew, "EW")
# __________________________________________


# _________ Make and plot the uncertainties ________

# ______alpha_s uncertainties_______ 
#       1) Take envelope of absolute value 
alphas_unc = [(b-a) / 2 for a, b in zip(diffs["CT18NNLO_as_0117-alphas"],diffs["CT18NNLO_as_0119-alphas"])]
alphas_dict = {"Alpha_s": alphas_unc}
print("{sm} alphas = {rel lin keepnorm} "+ " ".join(f"{j:.8f}" for j in alphas_unc))
    
# scale uncertainties:  
#       1) up_envelope of variations
#       2) down_envelope of variations  (split into two sources as shapes differ)

'''
scaleUp_unc = [f"{a:.8f}" for a in diffs["CT18NNLOupEnvelope"]]
scaleDown_unc = [f"{a:.8f}" for a in diffs["CT18NNLOdownEnvelope"]]
scale_dict = {"Scale_up": scaleUp_unc, "Scale_down": scaleDown_unc}
print("{sm} scaleUp = {rel lin keepnorm} "+ " ".join(j for j in scaleUp_unc))
print("{sm} scaleDown = {rel lin keepnorm} "+ " ".join(j for j in scaleDown_unc))
'''

scale = [max(abs(x),abs(y)) for x, y in zip(diffs["CT18NNLOupEnvelope"], diffs["CT18NNLOdownEnvelope"])]
scale_dict = {"Scale": scale}
print("{sm} scale = {rel lin keepnorm} "+ " ".join(f"{j:.8f}" for j in scale))

print("{sm} scale-1-2 = {rel lin keepnorm} "+ " ".join(f"{j:.8f}" for j in diffs["CT18NNLO-1-2"]))
print("{sm} scale-2-2 = {rel lin keepnorm} "+ " ".join(f"{j:.8f}" for j in diffs["CT18NNLO-2-2"]))
print("{sm} scale-2-1 = {rel lin keepnorm} "+ " ".join(f"{j:.8f}" for j in diffs["CT18NNLO-2-1"]))
print("{sm} scale-0.5-0.5 = {rel lin keepnorm} "+ " ".join(f"{j:.8f}" for j in diffs["CT18NNLO-0.5-0.5"]))
print("{sm} scale-0.5-1 = {rel lin keepnorm} "+ " ".join(f"{j:.8f}" for j in diffs["CT18NNLO-0.5-1"]))
print("{sm} scale-1-0.5 = {rel lin keepnorm} "+ " ".join(f"{j:.8f}" for j in diffs["CT18NNLO-1-0.5"]))

# ew uncertainties: 
#       1) multiplicative variation 
ew_unc = [a for a in diffs["CT18NNLO_multi"]]
ew_dict = {"EW": ew_unc}
print("{sm} ew = {rel lin keepnorm} "+ " ".join(f"{j:.8f}" for j in ew_unc))

# pdf uncertainties: 
#       1) quadratic sum up/down (divide by 1.645 for 68% CL)
#       2) NP for each nominal PDF (excluding ATLASPDF)

'''
pdf_var = [f"{a/1.645:.4f},{b/1.645:.4f}" for a, b in zip(diffs["CT18NNLO_-1-1-set-1_qudrat_sum_up"],diffs["CT18NNLO_-1-1-set-1_qudrat_sum_down"])]
print("{sm} pdf_var = {rel lin keepnorm} "+ " ".join(j for j in pdf_var))
pdf_NNPDF40 = [a for a in diffs["NNPDF40_nnlo_as_01180"]]
pdf_NNPDF30 = [a for a in diffs["NNPDF30_nnlo_as_0118"]]
pdf_MSHT20 = [a for a in diffs["MSHT20nnlo_as118"]]
pdf_CT18qed = [a for a in diffs["CT18qed_proton"]]
pdf_CT14 = [a for a in diffs["CT14nnlo"]]

pdf_dict = {"NNPDF40": pdf_NNPDF40,
            "NNPDF30": pdf_NNPDF30,
            "MSHT20": pdf_MSHT20,
            "CT18qed": pdf_CT18qed,
            "CT14": pdf_CT14,
            "PDF_var": pdf_var}

print("{sm} pdf_NNPDF40 = {rel lin keepnorm} "+ " ".join(f"{j:.6f}" for j in pdf_NNPDF40))
print("{sm} pdf_NNPDF30 = {rel lin keepnorm} "+ " ".join(f"{j:.6f}" for j in pdf_NNPDF30))
print("{sm} pdf_MSHT20 = {rel lin keepnorm} "+ " ".join(f"{j:.6f}" for j in pdf_MSHT20))
print("{sm} pdf_CT18qed = {rel lin keepnorm} "+ " ".join(f"{j:.6f}" for j in pdf_CT18qed))
print("{sm} pdf_CT14 = {rel lin keepnorm} "+ " ".join(f"{j:.6f}" for j in pdf_CT14))
'''
# pdf uncertainties: 
#       2) envelope of other pdfs (exluding ATLAS)
'''
pdf_lists = [diffs['NNPDF40_nnlo_as_01180'], diffs['NNPDF30_nnlo_as_0118'], diffs['MSHT20nnlo_as118'], diffs['CT18qed_proton'], diffs['CT14nnlo']]
highest_values = [max(values) for values in zip(*pdf_lists)]
lowest_values = [min(values) for values in zip(*pdf_lists)]
pdf_env = [f"{a:.4f},{b:.4f}" for a, b in zip(highest_values,lowest_values)]
print("{sm} pdf_env = {rel lin keepnorm} "+ " ".join(j for j in pdf_env))
pdf_dict = {"PDF_env": pdf_env,
            "PDF_var": pdf_var}
'''

# pdf uncertainties: 
#       1) NP for 90% member variations with sqrt(sum(diff**2)) > 0.05 (gives 9 of 58 total variations)

pdf_dict = {}
for i in pdf:
    #if i == "CT18NNLO":
    
    name = i.replace("-1-1-set-", "_ev")
    pdf_dict[name] = [a for a in diffs[i]]
    #print("{sm}" + f" {name} " + "= {rel lin keepnorm} "+ " ".join(f"{j/1.645:.8f}" for j in diffs[i]))
    print( f" '{name}': 0, " )

#pdf_uncertainty = [max(abs(x),abs(y)) for x, y in zip(pdf_dict["CT18NNLO__ev1_qudrat_sum_down"], pdf_dict["CT18NNLO__ev1_qudrat_sum_up"])]

#pdf_dict["quadsum_up"] = quadsum_up
#pdf_dict["quadsum_down"] = quadsum_down

#pdf_uncertainty = [max(abs(x),abs(y)) for x, y in zip(pdf_dict["quadsum_down"], pdf_dict["quadsum_up"])]

#print("{sm}" + "quadsum" + "= {rel lin keepnorm} "+ " ".join(f"{(i-j)/2:.6f}" for i,j in zip(pdf_dict["CT18NNLO__ev1_qudrat_sum_up"], pdf_dict["CT18NNLO__ev1_qudrat_sum_down"])))
#print("{sm} pdf = {rel lin keepnorm} "+ " ".join(f"{j:.8f}" for j in pdf_uncertainty))

plotUnc(ew_dict, "EW_unc")
plotUnc(scale_dict, "Scale_unc")
plotUnc(alphas_dict,  "Alphas_unc")
plotUnc(pdf_dict, "PDF_unc")


# ___________________________________________

# ___________ print the nominal _____________
print("sm_"+nominal+" = ", " ".join(f"{i:.8f}" for i in xs[nominal])+'\n')



#printDiff(diffs)
#average = getAverage(diffs, "pdf_avg")
#envelope = getEnvelope(diffs, "pdf_env")

#printDiff(envelope)
#printDiff(average)