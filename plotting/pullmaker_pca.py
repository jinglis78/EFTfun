from plottingUtils import Plotter
import ROOT 
import re

# Instantiate the Plotter class
plotter = Plotter()


do_cll1 = True

# List of ROOT files
directory = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/eft_fun_top/eft-fun/results/u35_05-11-24/"

# Define file names
files = {
    "Env": directory + "mT_elmu_env.root",
    "n=6": directory + "mT_elmu_pca_x6.root",
    "n=5": directory + "mT_elmu_pca_x5.root",
    "n=4": directory + "mT_elmu_pca_x4.root",
    "n=3": directory + "mT_elmu_pca_x3.root",
    "n=2": directory + "mT_elmu_pca_x2.root",
    "n=1": directory + "mT_elmu_pca_x1.root",
}

def convert_string_to_float(s):
    # Count leading zeros
    leading_zeros = len(s) - len(s.lstrip('0'))
    
    # Convert to float based on leading zeros
    return int(s) / (10 ** leading_zeros)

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
    i = 0
    if do_cll1:
        i = 1
    for obj in primitives:        
        if isinstance(obj, ROOT.TH1F):
            # Get the bin label
            label = obj.GetXaxis().GetBinLabel(i+1)
            #match = re.search(pattern, label)
            print (label)
            #value = float(match.group(1))
            #scale = value
           
        if isinstance(obj, ROOT.TGraphAsymmErrors):
            graph = obj
            # "clq3" is the first point
            x_value = graph.GetX()[i]
            y_value = graph.GetY()[i]
            y_error_low = graph.GetErrorYlow(i)
            y_error_high = graph.GetErrorYhigh(i)
            
    scale = scale
               
    pull = {
        "c": c,
        "coeff":  label,
        "value": 0,
        "err_low": y_error_low/scale,
        "err_high": y_error_high/scale
    }
    return pull

def makePullPlot(do_cll1):

    pulls = {"Env": {}, "n=1": {}, "n=2": {}, "n=3": {}, "n=4": {}, "n=5": {}, "n=6": {}}


    # Loop over files and get the pulls
    for c in files.keys():
        pull = get_pulls(c)
        pulls[c] = pull
        print (pull)

    # Create canvas
    canvas = ROOT.TCanvas("canvas", "Wilson Coefficient Pulls", 800, 800)

    canvas.SetBottomMargin(0.15)
    canvas.SetLeftMargin(0.1)
    canvas.SetRightMargin(0.1)
    canvas.SetTopMargin(0.1)


    # Define the number of pulls (y-axis categories)
    n_pulls = len(pulls)
    y_positions = list(range(1, n_pulls + 1))

    # Create a TGraphAsymmErrors to store values with errors
    graphs = []

    legend = ROOT.TLegend(0.7, 0.55, 0.9, 0.85)
    legend.SetFillStyle(0)
    legend.SetTextSize(0.045)
    legend.SetBorderSize(0)

    mg = ROOT.TMultiGraph()
    mg.GetYaxis().SetRangeUser(0.5, 7.5)  
    mg.GetXaxis().SetLimits(-0.4, 0.4)
    mg.GetXaxis().SetLabelSize(0.04)
    if do_cll1:
        mg.GetXaxis().SetLimits(-1.5, 1.5)


    # Fill the graph with the pull values and errors
    for i, key in enumerate(pulls):
        pull = pulls[key]
        
        graph = ROOT.TGraphAsymmErrors(1)
        
        # Set point (x = value, y = position)
        graph.SetPoint(i, pull['value'], y_positions[i])
        
        # Set asymmetric errors (x error is low/high, y error is zero since it's a categorical variable)
        graph.SetPointError(i, pull['err_low'], pull['err_high'], 0, 0)
        
        graph.SetMarkerColor(1)  # Use cyclic coloring
        graph.SetLineColor(1)
        
        # Set axis ranges
        graph.GetXaxis().SetLimits(0.7, 1.3)  # Set x-axis range
        graph.GetYaxis().SetRangeUser(0.5, n_pulls + 0.5)  # Set y-axis range to fit all pulls

        # Set axis labels
        graph.GetXaxis().SetTitle(r"Pull on c^{(1)}_{ll}")
        graph.GetYaxis().SetLabelSize(0)
        

        # Customize marker style
        graph.SetMarkerStyle(21)
        graph.SetMarkerColor(i+1)
        graph.SetLineColor(i+1)
        graph.SetLineWidth(3)
        graph.SetMarkerStyle(20)


        graph.GetYaxis().SetLabelSize(0)
        graph.GetYaxis().SetTickSize(0)
        
        graphs.append(graph)
        
        legentry  = key
        
        # Add entry to legend
        legend.AddEntry(graph, legentry, "lp")
        
        mg.Add(graph)
        


    # Draw the graph with error bars
    graphs[0].Draw("AP")
    graphs[1].Draw("AP")
    graphs[2].Draw("AP")

    # Set y-axis labels
    histo = ROOT.TH2F("histo", "", 1, -1.5, 1.5, 3, 0, 3)

    histo.GetYaxis().SetLabelSize(1)  # Remove numbers
    histo.GetYaxis().SetTickLength(1)  # Remove ticks

    histo.GetXaxis().SetTitle()

    histo.Draw("Pull on c^{(1)}_{ll}")

    mg.GetYaxis().SetLabelSize(0)
    mg.GetYaxis().SetTickSize(0)

    # Draw the multigraph
    mg.Draw("P same")

    # Add horizontal dotted lines at 2.5, 1.5, 3.5
    lines = []
    for y_value in [1.5,2.5,3.5,4.5,5.5,6.5]:
        xrange = 0.4
        if do_cll1:
            xrange = 1.5
        line = ROOT.TLine(-xrange, y_value, xrange, y_value)
        line.SetLineStyle(2)  # Dotted line
        line.SetLineColor(ROOT.kGray+1)  # Grey color
        line.Draw()
        lines.append(line)

    # Add vertical dotted line at x = 0
    vline = ROOT.TLine(0, 0.5, 0, 7.5)

    vline.SetLineStyle(2)  # Dotted line
    vline.SetLineColor(ROOT.kGray+1)  # Grey color
    vline.Draw()

    latex = ROOT.TLatex()
    latex.SetTextSize(0.05)   # Set text size
    latex.SetTextColor(ROOT.kBlack)  # Set text color

    xlabel = r"Pull on c^{(3)}_{lq} * 100"
    xlabelx = -0.15
    if do_cll1:
        xlabel = r"Pull on c^{(1)}_{ll}"
        xlabelx = -0.25
        
        
    latex.DrawLatex(-0.15, -0.5, xlabel)  # 

    legend.Draw()

    plotter.ATLASLabel(0.12,0.92,"Internal")
    #myText(0.49, 0.97, 1, 0.042, channel)
    plotter.myText(0.49, 0.92, 1, 0.042, "Expected 68% CL limits")


    # Draw the canvas
    canvas.Update()
    filename = "pca_pulls_plot_clq3.pdf"
    if do_cll1:
        filename = "pca_pulls_plot_cll1.pdf"
    canvas.SaveAs(plotter.outdir+filename)
    
for do_cll1 in [True, False]:
    makePullPlot(do_cll1)