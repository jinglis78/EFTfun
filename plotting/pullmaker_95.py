from plottingUtils import Plotter
import ROOT 
import re

# Instantiate the Plotter class
plotter = Plotter()

# Where pulls_each is stored "
directory = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/eft_fun_top/eft-fun/results/"+plotter.results_folder+"/"

# If you want to do pulls_all
doAll = False

# Define file names
files = {
    "comb": {"lin_quad": directory + "mt_elmu.root", "lin": directory + "mt_elmu_lin.root"},
    "el": {"lin_quad": directory + "mt_el.root", "lin": directory + "mt_el_lin.root"},
    "mu": {"lin_quad": directory + "mt_mu.root", "lin": directory +  "mt_mu_lin.root"}
}


# Define Wilson coefficients and their order on the y-axis
wilson_coefficients = ["clq3", "cll1", "cHl3", "cHq3"]
n_coeffs = len(wilson_coefficients)

# Open files and retrieve the pulls
def get_pulls(file_name):
    file = ROOT.TFile.Open(file_name)
    canvas = file.Get("c_bestfit_each")
    if doAll:
        canvas = file.Get("c_bestfit_all")
    primitives = canvas.GetListOfPrimitives()

    pulls = {}
    scale_factors = {"clq3": 0.01, "cll1":0.01, "cHl3":0.01, "cHq3": 0.01}
    pattern = r"#times([-+]?[0-9]*\.?[0-9]+)"
    for obj in primitives:
        
        if isinstance(obj, ROOT.TH1F):
            # Retrieve bin label
            for bin_idx in range(1, obj.GetNbinsX() + 1):
                # Get the bin label
                label = obj.GetXaxis().GetBinLabel(bin_idx)
                for coeff in wilson_coefficients:
                    if coeff in label:
                        #print ("coeff: ", coeff)
                        match = re.search(pattern, label)
                        if match:
                            #print ("This is match: ", match)
                            value = float(match.group(1))
                            if coeff == "clq3":    
                                #print ("This is match: ", value)
                                scale_factors[coeff] = 1/value 
                            else:    
                                #print ("This is match: ", value)
                                scale_factors[coeff] = 0.01/value 
        
        #print (scale_factors)
        if isinstance(obj, ROOT.TGraphAsymmErrors):
            graph = obj
            for point_idx in range(graph.GetN()):
                x_value = graph.GetX()[point_idx]
                y_value = graph.GetY()[point_idx]
                y_error_low = graph.GetErrorYlow(point_idx)
                y_error_high = graph.GetErrorYhigh(point_idx)
                
 
                    
                pulls[wilson_coefficients[point_idx]] = {
                    "value": y_value*scale_factors[wilson_coefficients[point_idx]],
                    "err_low": y_error_low*scale_factors[wilson_coefficients[point_idx]],
                    "err_high": y_error_high*scale_factors[wilson_coefficients[point_idx]]
                }
                
    return pulls

# Gather pulls for all files
pulls = {coeff: {"comb": {}, "el": {}, "mu": {}} for coeff in wilson_coefficients}

for coeff in wilson_coefficients:
    for category in ["comb", "el", "mu"]:
        pulls[coeff][category]["lin_quad"] = get_pulls(files[category]["lin_quad"])[coeff]
        pulls[coeff][category]["lin"] = get_pulls(files[category]["lin"])[coeff]

# Create the canvas and plot
canvas = ROOT.TCanvas("canvas", "Wilson Coefficient Pulls", 800, 600)
mg = ROOT.TMultiGraph()
current_y_min = mg.GetYaxis().GetXmin()
current_y_max = mg.GetYaxis().GetXmax()
mg.GetYaxis().SetRangeUser(0.5, 4.5)  
mg.GetXaxis().SetLabelSize(0.035)
mg.GetXaxis().SetLimits(-0.02, 0.02)

# Set colors and styles for the different categories and types
colors = {"comb": ROOT.kBlack, "el": ROOT.kRed, "mu": ROOT.kBlue}
styles = {"lin": 1, "lin_quad": 2}

# Set up the graphs for each coefficient
graphs = {coeff: [] for coeff in wilson_coefficients}

offsets = {"lin": {"comb": -0.15, "el": 0.05, "mu": -0.05}, "lin_quad": {"comb": 0.15, "el": 0.35, "mu": 0.25}}

errorlength = {}

# Plot each Wilson coefficient's pulls
for i, coeff in enumerate(wilson_coefficients):
    y_base = n_coeffs - i 
    for category in ["comb", "el", "mu"]:
        for pull_type in ["lin", "lin_quad"]:
            pull = pulls[coeff][category][pull_type]
            x_val = pull["value"]
            x_err_low = pull["err_low"]
            x_err_high = pull["err_high"]
            
        
            errorlength[category+"_"+pull_type+"_"+coeff] = abs(x_err_high)+abs(x_err_low)
            
            if coeff == "clq3":
                print (category, pull_type, coeff, ": ", f"{x_val:.4f}", f"[+{x_err_high:.4f} , ", f"-{x_err_low:.4f}]")
            else:
                print (category, pull_type, coeff, ": ", f"{x_val*100:.2f}", f"[+{x_err_high*100:.2f} ,",f"-{x_err_low*100:.2f}]")
                
            y_val = y_base + offsets[pull_type][category]

            graph = ROOT.TGraphAsymmErrors(1)
            graph.SetPoint(0, x_val, y_val)
            graph.SetPointError(0, x_err_low, x_err_high, 0, 0)
            graph.SetLineColor(colors[category])
            graph.SetLineStyle(styles[pull_type])
            graph.SetLineWidth(3)
            graph.SetMarkerStyle(20)
            graphs[coeff].append(graph)
            mg.Add(graph)

print (errorlength)

print (pulls)
# Set y-axis labels
histo = ROOT.TH2F("histo", "", 1, -0.05, 0.05, n_coeffs, 0, n_coeffs)
for i, coeff in enumerate(wilson_coefficients):
    histo.GetYaxis().SetBinLabel(n_coeffs - i, coeff)
    
histo.GetYaxis().SetLabelSize(1)  # Remove numbers
histo.GetYaxis().SetTickLength(0)  # Remove ticks

canvas.SetBottomMargin(0.15)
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
for y_value in [1.5, 2.5, 3.5]:
    line = ROOT.TLine(-0.02, y_value, 0.02, y_value)

    line.SetLineStyle(2)  # Dotted line
    line.SetLineColor(ROOT.kGray+1)  # Grey color
    line.Draw()
    lines.append(line)

# Add vertical dotted line at x = 0
vline = ROOT.TLine(0, 0.5, 0 , n_coeffs+0.5)

vline.SetLineStyle(2)  # Dotted line
vline.SetLineColor(ROOT.kGray+1)  # Grey color
vline.Draw()

latex = ROOT.TLatex()
latex.SetTextSize(0.05)   # Set text size
latex.SetTextColor(ROOT.kBlack)  # Set text color

if doAll:
    latex.DrawLatex(-1.15, 4.1, r"c^{(3)}_{lq}\times100")  # 
    latex.DrawLatex(-1.15, 3.1, r"c^{(1)}_{ll}\times0.01")  # 
    latex.DrawLatex(-1.15, 2.1, r"c^{(3)}_{Hl}\times0.01")  # 
    latex.DrawLatex(-1.15, 1.1, r"c^{(3)}_{Hq}\times0.01")  # 
    
else:
    latex.DrawLatex(-0.0245, 4.05, r"c^{(3)}_{lq}")  # 
    latex.DrawLatex(-0.0295, 3.05, r"c^{(1)}_{ll} / 100")  # 
    latex.DrawLatex(-0.0295, 2.05, r"c^{(3)}_{Hl} / 100")  # 
    latex.DrawLatex(-0.0295, 1.05, r"c^{(3)}_{Hq} / 100")  # 


# Create legend
legend = ROOT.TLegend(0.6, 0.73, 0.8, 0.88)
legend.SetFillStyle(0)
legend.SetTextSize(0.034)
legend.SetBorderSize(0)
legend.AddEntry(graphs["clq3"][1], "Linear+Quad", "l")
legend.AddEntry(graphs["clq3"][0], "Linear Only", "l")
legend.AddEntry(graphs["clq3"][2], "Electron", "l")
legend.AddEntry(graphs["clq3"][4], "Muon", "l")
legend.AddEntry(graphs["clq3"][0], "Elec+Muon", "l")

latex.DrawLatex(0.45, -0.1, r"c_{i} /\Lambda^{2} [TeV^{-2}]")  # 
    
legend.Draw()
channel = r"pp \rightarrow l^{\pm} \nu"
plotter.ATLASLabel(0.21,0.92,"Internal")
#myText(0.49, 0.97, 1, 0.042, channel)
text = "Expected 95% CL limits"
if "data" in plotter.results_folder:
    text = "Observed 95% CL limits"
    
plotter.myText(0.51, 0.92, 1, 0.042, text)

canvas.Update()
name = "wilson_pulls_each_"+plotter.results_folder
if doAll:
    name = "wilson_pulls_each_"+plotter.results_folder
canvas.SaveAs(plotter.outdir+name+".pdf")
