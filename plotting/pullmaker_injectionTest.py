from plottingUtils import Plotter
import ROOT 
import re

# Instantiate the Plotter class
plotter = Plotter()

# List of ROOT files
directory = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/eft_fun_top/eft-fun/results/"+plotter.results_folder+"/"

def convert_string_to_float(s):
    # Count leading zeros
    leading_zeros = len(s) - len(s.lstrip('0'))
    
    # Convert to float based on leading zeros
    return int(s) / (10 ** leading_zeros)

import ROOT

# Define file names
files = {
    "1": directory + "mt_elmu_inj1.root",
    "01": directory + "mt_elmu_inj01.root",
    "001": directory + "mt_elmu_inj001.root"
}

c_values = ["1", "0.1", "0.01"]


# Open files and retrieve the pull on clq3
def get_pulls(c):
    file_name = files[c]
    file = ROOT.TFile.Open(file_name)
    canvas = file.Get("c_bestfit_each")

    primitives = canvas.GetListOfPrimitives()

    pull = {}
    
    label = ""
    y_value = ""
    y_error_high = ""
    y_error_low =""
   
    pattern = r"#times([-+]?[0-9]*\.?[0-9]+)"
    scale = 1
    for obj in primitives:        
        if isinstance(obj, ROOT.TH1F):
            # Get the bin label
            label = obj.GetXaxis().GetBinLabel(1)
            match = re.search(pattern, label)
            value = float(match.group(1))
            scale = value
           
        if isinstance(obj, ROOT.TGraphAsymmErrors):
            graph = obj
            # "clq3" is the first point
            x_value = graph.GetX()[0]
            
                    
            y_value = graph.GetY()[0]
            y_error_low = graph.GetErrorYlow(0)
            y_error_high = graph.GetErrorYhigh(0)
            
    scale = scale*convert_string_to_float(c)
               
    pull = {
        "c": convert_string_to_float(c),
        "coeff":  label,
        "value": y_value/scale,
        "err_low": y_error_low/scale,
        "err_high": y_error_high/scale
    }
    return pull

pulls = {"1": {}, "01": {}, "001": {}}

# Loop over files and get the pulls
for c in files.keys():
    pull = get_pulls(c)
    pulls[c] = pull
    print (pull)
    

colors = [ROOT.kRed, ROOT.kBlue, ROOT.kGreen]

# Create canvas
canvas = ROOT.TCanvas("canvas", "Pull Plot", 800, 600)

# Define the number of pulls (y-axis categories)
n_pulls = len(pulls)
y_positions = list(range(1, n_pulls + 1))

# Create a TGraphAsymmErrors to store values with errors
graphs = []

legend = ROOT.TLegend(0.6, 0.7, 0.8, 0.9)
legend.SetFillStyle(0)
legend.SetTextSize(0.04)
legend.SetBorderSize(0)

mg = ROOT.TMultiGraph()
mg.GetYaxis().SetRangeUser(0.5, 3.5)  
mg.GetXaxis().SetLimits(0.7, 1.3)


# Fill the graph with the pull values and errors
for i, key in enumerate(pulls):
    pull = pulls[key]
    
    graph = ROOT.TGraphAsymmErrors(1)
    
    # Set point (x = value, y = position)
    graph.SetPoint(i, pull['value'], y_positions[i])
    
    # Set asymmetric errors (x error is low/high, y error is zero since it's a categorical variable)
    graph.SetPointError(i, pull['err_low'], pull['err_high'], 0, 0)
    
    graph.SetMarkerColor(colors[i])  # Use cyclic coloring
    graph.SetLineColor(colors[i])
    
    # Set axis ranges
    graph.GetXaxis().SetLimits(0.7, 1.3)  # Set x-axis range
    graph.GetYaxis().SetRangeUser(0.5, n_pulls + 0.5)  # Set y-axis range to fit all pulls

    # Set axis labels
    graph.GetXaxis().SetTitle(r"Pull on c^{(3)}_{lq}")
    graph.GetYaxis().SetLabelSize(0)

    # Customize marker style
    graph.SetMarkerStyle(21)
    graph.SetMarkerColor(colors[i])
    graph.SetLineColor(colors[i])
    graph.SetLineWidth(3)
    graph.SetMarkerStyle(20)


    graph.GetYaxis().SetLabelSize(0)
    graph.GetYaxis().SetTickSize(0)
    
    graphs.append(graph)
    
    legentry  = r" c^{(3)}_{lq} = " + str(convert_string_to_float(key))
    
    # Add entry to legend
    legend.AddEntry(graph, legentry, "lp")
    
    mg.Add(graph)
    


# Draw the graph with error bars
graphs[0].Draw("AP")
graphs[1].Draw("AP")
graphs[2].Draw("AP")

# Set y-axis labels
histo = ROOT.TH2F("histo", "", 1, 0.7, 1.3, 3, 0, 3)
    
histo.GetYaxis().SetLabelSize(1)  # Remove numbers
histo.GetYaxis().SetTickLength(0)  # Remove ticks
histo.GetXaxis().SetTitle("c_i / Λ^2 [TeV^{-2}]")


canvas.SetBottomMargin(0.2)
canvas.SetLeftMargin(0.2)
canvas.SetRightMargin(0.2)
canvas.SetTopMargin(0.1)

histo.Draw()


mg.GetYaxis().SetLabelSize(0)
mg.GetYaxis().SetTickSize(0)

# Draw the multigraph
mg.Draw("P same")

# Add horizontal dotted lines at 2.5, 1.5, 3.5
lines = []
for y_value in [1.5, 2.5]:
    line = ROOT.TLine(0.7, y_value, 1.3, y_value)

    line.SetLineStyle(2)  # Dotted line
    line.SetLineColor(ROOT.kGray+1)  # Grey color
    line.Draw()
    lines.append(line)

# Add vertical dotted line at x = 0
vline = ROOT.TLine(1, 0.5, 1 , 3.5)

vline.SetLineStyle(2)  # Dotted line
vline.SetLineColor(ROOT.kGray+1)  # Grey color
vline.Draw()

latex = ROOT.TLatex()
latex.SetTextSize(0.05)   # Set text size
latex.SetTextColor(ROOT.kBlack)  # Set text color


latex.DrawLatex(0.55, 3.1, r"c^{(3)}_{lq}\times100")  # 
latex.DrawLatex(0.55, 2.1, r"c^{(3)}_{lq}\times10")  # 
latex.DrawLatex(0.6, 1.1, r"c^{(3)}_{lq}")  # 

latex.DrawLatex(1.08, -0.04, r"c_{i} /\Lambda^{2} [TeV^{-2}]")  # 
    
legend.Draw()
channel = r"pp \rightarrow l^{\pm} \nu"
plotter.ATLASLabel(0.22,0.93,"Internal")
#myText(0.49, 0.97, 1, 0.042, channel)
plotter.myText(0.49, 0.93, 1, 0.042, "Expected 68% CL limits")

# Draw the canvas
canvas.Update()
canvas.SaveAs(plotter.outdir+"injectiontest_pulls_plot.pdf")