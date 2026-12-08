from plottingUtils import Plotter
import ROOT 
import re

# Instantiate the Plotter class
plotter = Plotter()

wilson_coefficients = ["clq3", "cll1", "cHl3", "cHq3"]

def getPull(file_name, coeff_int):
    
    coeff = wilson_coefficients[coeff_int]

    scale_factor = 1
    pattern = r"#times([-+]?[0-9]*\.?[0-9]+)"
    
    # open root file 
    file = ROOT.TFile.Open(file_name)
    canvas = file.Get("c_bestfit_each")
    print (file_name,coeff_int, canvas)
    primitives = canvas.GetListOfPrimitives()
    for obj in primitives:
        if isinstance(obj, ROOT.TH1F):
            # Retrieve bin label
            for bin_idx in range(1, obj.GetNbinsX() + 1):
                # Get the bin label
                label = obj.GetXaxis().GetBinLabel(bin_idx)

                if coeff in label:
                    match = re.search(pattern, label)
                    if match: 
                        # Get the scaling factor
                        value = float(match.group(1))
                        scale_factor = 1.0 / value
                    
    
    for obj in primitives:                      
        if isinstance(obj, ROOT.TGraphAsymmErrors):
            graph = obj
            
            x_value = graph.GetX()[coeff_int]
            y_value = graph.GetY()[coeff_int]
            y_error_low = graph.GetErrorYlow(coeff_int)
            y_error_high = graph.GetErrorYhigh(coeff_int)
            
            pull = {
                "err_low": y_error_low*scale_factor,
                "err_high": y_error_high*scale_factor
            }
            

            return pull


def plot(coeff_int):

    bins = [200, 250, 300, 350, 425, 500, 600, 750, 900, 1100, 1400, 2000]
    direc = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/eft_fun_top/eft-fun/results/"+plotter.results_folder+"/"
    
    
    coeff = wilson_coefficients[coeff_int]
    print (coeff)
    
    # Check for SetAtlasStyle and call it
    if hasattr(ROOT, "SetAtlasStyle"):
        ROOT.SetAtlasStyle()
    else:
        print("SetAtlasStyle is not defined in AtlasStyle.C")
    
    pulls = {}
    pulls_lin = {}
    
    for i in range(1,12):

        file_name = direc + f"mt_elmu_{i}.root"
        
        pulls[i] = getPull(file_name, coeff_int)
        
        file_name_lin = direc + f"mt_elmu_{i}.root"
        
        pulls_lin[i] = getPull(file_name_lin, coeff_int)
    
    
    print (pulls)
    print (pulls_lin)
    
    # Make a ROOT.TGraphAsymmErrors to plot the clipping results, put them on a multigraph
    canvas = ROOT.TCanvas("canvas", "Wilson Coefficient Pulls", 800, 600)
    canvas.SetLeftMargin(0.15)
    canvas.SetBottomMargin(0.15)
    
    mg = ROOT.TMultiGraph()

    mg.GetYaxis().SetRangeUser(-1, 1)  
    
    if coeff == "clq3":
        mg.GetYaxis().SetRangeUser(-0.06, 0.06)  
    mg.GetXaxis().SetLimits(0, 5)
    
    graph_low = ROOT.TGraphAsymmErrors(1)
    graph_high = ROOT.TGraphAsymmErrors(1)
    
    for i in range(1,12):
        graph_low.SetPoint(i, bins[i]/1000, -pulls[i]["err_low"])
        graph_low.SetLineWidth(3)
        graph_low.SetMarkerStyle(20)
        
        graph_high.SetPoint(i, bins[i]/1000, pulls[i]["err_high"])
        graph_high.SetLineWidth(3)
        graph_high.SetMarkerStyle(20)
        

    graph_low.RemovePoint(0)
    graph_high.RemovePoint(0)
    
    graph_low_lin = ROOT.TGraphAsymmErrors(1)
    graph_high_lin = ROOT.TGraphAsymmErrors(1)
    
    for i in range(1,12):
        graph_low_lin.SetPoint(i, bins[i]/1000, -pulls_lin[i]["err_low"])
        graph_low_lin.SetLineWidth(3)
        graph_low_lin.SetMarkerStyle(20)
        
        graph_high_lin.SetPoint(i, bins[i]/1000, pulls_lin[i]["err_high"])
        graph_high_lin.SetLineWidth(3)
        graph_high_lin.SetMarkerStyle(20)
        

    graph_low_lin.RemovePoint(0)
    graph_high_lin.RemovePoint(0)


    mg.Add(graph_low)
    mg.Add(graph_high)
    
    '''
    mg.Add(graph_low_lin)
    mg.Add(graph_high_lin)
    
    
    # Create a spline (e.g., TSpline3 for a cubic spline)
    spline_low = ROOT.TSpline3("spline", graph_low)
    spline_low.SetLineColor(ROOT.kRed)
    spline_low.SetLineWidth(2)
    
    # Create a spline (e.g., TSpline3 for a cubic spline)
    spline_high = ROOT.TSpline3("spline", graph_high)
    spline_high.SetLineColor(ROOT.kRed)
    spline_high.SetLineWidth(2)
    '''
    
    coeff_title = "c^{(3)}_{lq}/\Lambda^{2} [TeV^{-2}]"
    
    if coeff_int == 2:
        coeff_title = "c^{(3)}_{Hl}/\Lambda^{2} [TeV^{-2}]"
    
    # Set the axis titles
    mg.GetXaxis().SetTitle("M_{cut} [TeV]")  # x-axis label
    mg.GetXaxis().SetTitleOffset(1.2)
    mg.GetYaxis().SetTitle(coeff_title)  
    
    # Draw the graph and the fit
    mg.Draw("P same")
    
    if coeff == "cHl3":
        form_high = "[0] + [2]/x + [1]/(x*x)"
        form_low = "[0] + [2]/x +[1]/(x*x)"
    
    if coeff == "clq3":
        #form_high = "[0]/(x*x*x*x*x) + [1]*x*x + 0.002"
        #form_low = "[0]/(x*x*x*x*x) + [1]*x*x -0.002"
        form_high = "[0] + [1]/(x*x) + [2]/(x*x*x*x*x)"
        form_low = "[0]  +[1]/(x*x) + [2]/(x*x*x*x*x)"
    
    # Define the function to fit: A/x + B/x^2
    fit_function_low = ROOT.TF1("fit_function", form_low, 0.2, 5.0)  # specify the fitting range
    
    

     # Define the function to fit: A/x + B/x^2
    fit_function_high = ROOT.TF1("fit_function", form_high, 0.2, 5.0)  # specify the fitting range
    
    fit_function_high.SetLineColor(2)
    fit_function_low.SetLineColor(2)
    
    if coeff == "clq3":
        fit_function_high.SetParameters(1, -0.1)  # Initial guesses for A and B
        fit_function_low.SetParameters(-1, 0.1)  # Initial guesses for A and B

    # Perform the fit on graph_low
    graph_high.Fit(fit_function_high, "R")
    graph_low.Fit(fit_function_low, "R")
    
    legend = ROOT.TLegend(0.7, 0.7, 0.9, 0.9)
    legend.SetFillStyle(0)
    legend.SetTextSize(0.04)
    legend.SetBorderSize(0)
    
    legend.AddEntry(fit_function_high, coeff_title, "lp")
    
    legend.Draw("same")

    
    fit_function_high.Draw("same")
    fit_function_low.Draw("same")
    
    line = ROOT.TLine(0, 0, 5, 0)

    line.SetLineStyle(2)  # Dotted line
    line.SetLineColor(ROOT.kBlack)  # Grey color
    line.Draw()
    
    '''    
    # Define the function to fit: A/x + B/x^2
    fit_function_low_lin = ROOT.TF1("fit_function_lin", form_low, 0.2, 5.0)  # specify the fitting range

     # Define the function to fit: A/x + B/x^2
    fit_function_high_lin = ROOT.TF1("fit_function_lin", form_high, 0.2, 5.0)  # specify the fitting range
    
    if coeff == "clq3":
        fit_function_high_lin.SetParameters(1, -0.1)  # Initial guesses for A and B
        fit_function_low_lin.SetParameters(-1, 0.1)  # Initial guesses for A and B

    # Perform the fit on graph_low
    graph_high_lin.Fit(fit_function_high_lin, "R")
    graph_low_lin.Fit(fit_function_low_lin, "R")
    
    fit_function_high_lin.Draw("same")
    fit_function_low_lin.Draw("same")
    '''
    
    #spline_low.Draw("same")
    #spline_high.Draw("same")
    
    canvas.Update()
    
    channel = r"pp \rightarrow l^{\pm} \nu"
    plotter.ATLASLabel(0.7,0.9,"Internal")
    plotter.myText(0.7, 0.86, 1, 0.042, channel)
  
    canvas.SaveAs(plotter.outdir+"clipping_"+coeff+".pdf")
            
        
plot(0)
#plot(2)