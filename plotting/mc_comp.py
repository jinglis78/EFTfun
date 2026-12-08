from plottingUtils import Plotter
import ROOT 
import math

# Instantiate the Plotter class
plotter = Plotter()

    
def getXs(filename, histname):
    
    file = ROOT.TFile.Open(filename)
    h = file.Get(histname)
    
    xs = {}
    
    scale = 140000
    start_int = 2
    end_int = h.GetNbinsX() + 1
 
    
    if "EFT_effects" in filename: 
        scale = 1
        start_int = 1
        end_int = h.GetNbinsX() 
        
    
     # Loop over all bins (starting from 1 because ROOT histograms are 1-indexed)
    for i in range(start_int, end_int):
    
        # Get the bin content and error for bin i
        bin_value = h.GetBinContent(i)/scale
        bin_error = h.GetBinError(i)/scale
        # Store the bin number, value, and error in the dictionary
        xs[i-start_int] = (bin_value, bin_error)
    
    # Close the file after extraction
    file.Close()
    
    return xs
    

doElec = True

# Define histogram colors and marker styles
histCols = [1,2,3,4,7,6,8,9,10,11,12,13,14,15,16]
histMarkerStyles = ['kFullCircle','kFullCross','kFullDiamond','kFullSquare','kFullStar']

def makeMcPlot(doElec):

    #powheg_filename = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/W_MC/xsections_sherpa/wmunu_run2.root"
    powheg_filename = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/W_MC/Powheg/wmunu_slices_run2_CT18NNLO_Central.root"
    #sherpa_filename = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/W_MC/xsections_sherpa/wmunu_slices_run2_sherpa.root"
    sherpa_filename = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/W_MC/xsections_sherpa/sherpa_theory_systs_muon/wmunu_slices_run2_sherpa_Sherpa_CT18nnlo.root"
    madgraph_filename =  "/eos/user/j/jinglis/SMEFTgen/python/EFT_effects_top_1d_linquadcross_scaled_complete.root"
    
    dyturbo_filename = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/W_MC/DYTurbo/DYTurboNew/DYTurboEWuta_CT18NNLO.root"

    histname_sherpa = "wmunu_slices_run2_sherpa_highermtw_truth"
    histname_powheg = "wmunu_slices_run2_highermtw_truth"
    histname_madgraph = "hist_mt_mu_inc_SM_comb"
    histname_dyturbo = "DYTurboEWuta_CT18NNLO_highmtwSR_truth"

    # Conditional assignment for electron or muon channel
    if doElec:
        #powheg_filename = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/W_MC/xsections_sherpa/run2_W_comb.root"
        powheg_filename = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/W_MC/Powheg/run2_W_comb_CT18NNLO.root"
        #sherpa_filename = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/W_MC/xsections_sherpa/run2_W_comb_sherpa.root"
        sherpa_filename = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/W_MC/xsections_sherpa/Sherpa_systs/SherpaNominalEchannelWithCut/run2_W_comb_sherpa_Sherpa_CT18nnlo.root"
        
        
        #histname_sherpa = "run2_W_comb_sherpa_highmtwSR_truth"
        histname_sherpa = "run2_W_comb_sherpa_highmtwSR_truth"
        histname_powheg = "run2_W_comb_highmtwSR_truth"
        histname_madgraph = "hist_mt_el_inc_SM_comb"


    powheg = getXs(powheg_filename, histname_powheg)
    sherpa = getXs(sherpa_filename, histname_sherpa)
    print (sherpa)
    madgraph = getXs(madgraph_filename, histname_madgraph)
    
    dyturbo = getXs(dyturbo_filename, histname_dyturbo)

    if doElec: 
        # Electron CT18 file does not uses expontentiated EW corrections, apply them
        expEW_filename = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/W_MC/xsections_sherpa/Sherpa_systs/SherpaNominalEchannelWithCut/run2_W_comb_sherpa_Sherpa_EXPASSEW.root"
        expEW = getXs(expEW_filename, histname_sherpa)
        expEW_results = [round(v[0], 8) for v in expEW.values()]
        
        nomEW_filename = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/W_MC/xsections_sherpa/Sherpa_systs/SherpaNominalEchannelWithCut/run2_W_comb_sherpa.root"
        nomEW = getXs(nomEW_filename, histname_sherpa)
        nomEW_results = [round(v[0], 8) for v in nomEW.values()]
        
        print (expEW_results)
        print (nomEW_results)
        
        scales = [round(b/a,9) for a,b in zip(nomEW_results, expEW_results)]
        
        print (scales)
        
        # Extract and round the first entry for each key
        sherpavalues = [round(v[0], 8) for v in sherpa.values()]
        
        print (sherpavalues)
        
        sherpavalues = [round(b*a,8) for a,b in zip(sherpavalues, scales)]
        
        # Join the numbers into a space-separated string
        sherparesult = " ".join(map(str, sherpavalues))

        print("Sherpa: measured = ",sherparesult)

        
    else:
        
        # Extract and round the first entry for each key
        sherpavalues = [round(v[0], 8) for v in sherpa.values()]

        # Join the numbers into a space-separated string
        sherparesult = " ".join(map(str, sherpavalues))

        print("Sherpa: measured = ",sherparesult)

    if doElec:
        
        # Multiply the first element of each tuple in sherpa by the corresponding scale
        sherpa = {
            key: (value[0] * scales[key], value[1]) for key, value in sherpa.items()
        }

    # Output the result
    print(sherpa)

    # Extract and round the first entry for each key
    powhegvalues = [round(v[0], 8) for v in powheg.values()]

    # Join the numbers into a space-separated string
    powhegresult = " ".join(map(str, powhegvalues))

    print("Powheg: measured = ", powhegresult)
    
    # Extract and round the first entry for each key
    dyturbovalues = [round(v[0], 8) for v in dyturbo.values()]

    # Join the numbers into a space-separated string
    dyturboresult = " ".join(map(str, dyturbovalues))

    print("dyturbo: measured = ",  dyturboresult)


    output_file = "mc_comp_mu" if not doElec else "mc_comp_el"
    
    output_file = plotter.outdir+output_file

    n_bins = len(madgraph)

    # Create histograms
    h_sherpa = ROOT.TGraphAsymmErrors(n_bins)
    h_madgraph = ROOT.TGraphAsymmErrors(n_bins)
    h_powheg = ROOT.TGraphAsymmErrors(n_bins)
    h_dyturbo = ROOT.TGraphAsymmErrors(n_bins)

    h_rat_pow = ROOT.TGraphAsymmErrors(n_bins)
    h_rat_sher = ROOT.TGraphAsymmErrors(n_bins)
    h_rat_dyturbo = ROOT.TGraphAsymmErrors(n_bins)
    h_rat = ROOT.TGraphAsymmErrors(n_bins)

    labels = ["200-250", "250-300", "300-350", "350-425", "425-500", "500-600", "600-750", "750-900", "900-1100", "1100-1400", "1400-2000", "2000-5000"]
    # Initialize histogram properties
    for bin in range(n_bins):
        # Convert the data and errors to float
        sherpa_data = float(sherpa[bin][0])
        sherpa_error = float(sherpa[bin][1])
        madgraph_data = float(madgraph[bin][0])
        madgraph_error = float(madgraph[bin][1])
        powheg_data = float(powheg[bin][0])
        powheg_error = float(powheg[bin][1])
        dyturbo_data = float(dyturbo[bin][0])
        dyturbo_error = float(dyturbo[bin][1])
                            
        # Set points and errors for Sherpa
        h_sherpa.SetPoint(bin, bin + 0.5, sherpa_data)
        h_sherpa.SetPointError(bin, 0, 0, sherpa_error, sherpa_error)

        # Set points and errors for MadGraph
        h_madgraph.SetPoint(bin, bin + 0.3, madgraph_data)
        h_madgraph.SetPointError(bin, 0, 0, madgraph_error, madgraph_error)

        # Set points and errors for Powheg
        h_powheg.SetPoint(bin, bin + 0.7, powheg_data)
        h_powheg.SetPointError(bin, 0, 0, powheg_error, powheg_error)
        
        # Set points and errors for Powheg
        h_dyturbo.SetPoint(bin, bin + 0.1, dyturbo_data)
        h_dyturbo.SetPointError(bin, 0, 0, dyturbo_error, dyturbo_error)
        
        # Calculate ratio powheg/madgraph and sherpa/madgraph
        ratio_pow = powheg_data / madgraph_data if madgraph_data != 0 else 0
        ratio_sher = sherpa_data / madgraph_data if madgraph_data != 0 else 0
        ratio_dyturbo = dyturbo_data / madgraph_data if madgraph_data != 0 else 0

        # Propagate errors for the ratios using error propagation formula
        ratio_pow_error = ratio_pow * math.sqrt((powheg_error / powheg_data)**2 + (madgraph_error / madgraph_data)**2) if powheg_data != 0 and madgraph_data != 0 else 0
        ratio_sher_error = ratio_sher * math.sqrt((sherpa_error / sherpa_data)**2 + (madgraph_error / madgraph_data)**2) if sherpa_data != 0 and madgraph_data != 0 else 0
        ratio_dyturbo_error = ratio_dyturbo * math.sqrt((dyturbo_error / dyturbo_data)**2 + (madgraph_error / madgraph_data)**2) if dyturbo_data != 0 and madgraph_data != 0 else 0

        # Set points and errors in the ratio graphs
        h_rat_pow.SetPoint(bin, bin + 0.7, ratio_pow)
        h_rat_pow.SetPointError(bin, 0, 0, ratio_pow_error, ratio_pow_error)

        h_rat_sher.SetPoint(bin, bin + 0.5, ratio_sher)
        h_rat_sher.SetPointError(bin, 0, 0, ratio_sher_error, ratio_sher_error)
        
        h_rat_dyturbo.SetPoint(bin, bin + 0.1, ratio_dyturbo)
        h_rat_dyturbo.SetPointError(bin, 0, 0, ratio_dyturbo_error, ratio_dyturbo_error)
        
        
        h_rat.SetPoint(bin, bin + 0.3, 1)
        h_rat.SetPointError(bin, 0, 0, 0, 0)


    # Set styling for histograms
    h_madgraph.SetLineColor(histCols[0])
    h_madgraph.SetMarkerColor(histCols[0])
    h_madgraph.SetMarkerSize(1.5)
    h_madgraph.GetYaxis().SetTitle("d#sigma / d m_{T}^{W}  [pb / GeV]")
    h_madgraph.GetXaxis().SetLabelSize(0)

    h_sherpa.SetLineColor(histCols[1])
    h_sherpa.SetMarkerColor(histCols[1])
    h_sherpa.SetMarkerSize(1.5)
    h_sherpa.GetYaxis().SetTitle("Events")
    
    h_dyturbo.SetLineColor(histCols[3])
    h_dyturbo.SetMarkerColor(histCols[3])
    h_dyturbo.SetMarkerSize(1.5)
    h_dyturbo.GetYaxis().SetTitle("Events")

    h_powheg.SetLineColor(histCols[2])
    h_powheg.SetMarkerColor(histCols[2])
    h_powheg.SetMarkerSize(1.5)
    h_powheg.GetYaxis().SetTitle("Events")

    h_rat.SetLineColor(histCols[0])
    h_rat.SetMarkerColor(histCols[0])
    h_rat.SetMarkerSize(1.5)
    h_rat.GetYaxis().SetTitle("d#sigma / d m_{T}^{W}  [pb / GeV]")

    h_rat_sher.SetLineColor(histCols[1])
    h_rat_sher.SetMarkerColor(histCols[1])
    h_rat_sher.SetMarkerSize(1.5)
    h_rat_sher.GetYaxis().SetTitle("Events")
    
    h_rat_dyturbo.SetLineColor(histCols[3])
    h_rat_dyturbo.SetMarkerColor(histCols[3])
    h_rat_dyturbo.SetMarkerSize(1.5)
    h_rat_dyturbo.GetYaxis().SetTitle("Events")

    h_rat_pow.SetLineColor(histCols[2])
    h_rat_pow.SetMarkerColor(histCols[2])
    h_rat_pow.SetMarkerSize(1.5)
    h_rat_pow.GetYaxis().SetTitle("Events")


    x1 = 0.04
    x2 = 0.96
    y1 = 0.30
    y2 = 0.96
    gap = 0.02

    aScale = (y2-y1)/(y1-gap-x1)

    c2n = "c top"
    c1n = "c bottom"

    c = ROOT.TCanvas("c","c",1000,1000)
    c.SetLogy()
    c.Draw()
    c_2 = ROOT.TPad("c top", "c top", x1, x1, x2, y1-gap)
    c_2.Draw()
    c_2.SetTopMargin(0.045)
    c_2.SetBottomMargin(0.4) 
    c_2.SetFillStyle(0)

    c_1 = ROOT.TPad(c1n, c1n, x1, y1, x2, y2)
    c_1.Draw()
    c_1.SetLogy(1)
    c_1.SetTopMargin(0.14)
    c_1.SetBottomMargin(0.05)
    c_1.SetFillStyle(0)

    h_rat_pow.GetYaxis().SetNdivisions(505)
    h_rat_pow.GetYaxis().CenterTitle()
    h_rat_pow.GetYaxis().SetRangeUser(0.5, 1.5)
    h_rat_pow.SetTitle("")

    h_rat_pow.GetXaxis().SetTitleSize(aScale*h_sherpa.GetXaxis().GetTitleSize())
    h_rat_pow.GetXaxis().SetTickLength(aScale*h_sherpa.GetXaxis().GetTickLength())

    h_rat_pow.GetXaxis().SetLabelSize(0.1)
    h_rat_pow.GetXaxis().SetLabelOffset(0.02)
    h_rat_pow.GetYaxis().SetTitleSize(aScale*h_sherpa.GetYaxis().GetTitleSize())
    h_rat_pow.GetYaxis().SetLabelSize(aScale*h_sherpa.GetYaxis().GetLabelSize())
    h_rat_pow.GetYaxis().SetTitleOffset(0.5)

    line = ROOT.TLine (0, 1.0 , 12, 1.0)
    line.SetLineColor(1)
    line.SetLineStyle(7)


    c_2.cd()

    hist = ROOT.TH1F("hist", "Histogram with Bin Labels", n_bins, 0, n_bins)
    hist.SetStats(0)

    hist.SetMarkerStyle(20)
    hist.SetMarkerColor(ROOT.kBlack)
    hist.SetLineColor(ROOT.kBlack)
    hist.SetFillColor(ROOT.kGreen)
    hist.GetYaxis().SetRangeUser(0.8,1.2)
    hist.GetYaxis().SetNdivisions(505)
    hist.GetYaxis().SetTitle("#frac{Prediction}{MadGraph}")
    hist.GetXaxis().SetTitle("m_{T}^{W} [GeV]")

    hist.GetXaxis().SetTitleSize(aScale*h_madgraph.GetXaxis().GetTitleSize())
    hist.GetXaxis().SetTickLength(aScale*h_madgraph.GetXaxis().GetTickLength())

    hist.GetXaxis().SetLabelSize(0.1)
    hist.GetXaxis().SetLabelOffset(0.02)
    hist.GetYaxis().SetTitleSize(aScale*h_madgraph.GetYaxis().GetTitleSize())
    hist.GetYaxis().SetLabelSize(aScale*h_madgraph.GetYaxis().GetLabelSize())
    hist.GetYaxis().SetTitleOffset(0.5)

    for i in range(1, n_bins + 1):
        #print (labels[i-1])
        hist.GetXaxis().SetBinLabel(i, labels[i-1])

    hist.SetStats(0)  # Hide statistics box
    hist.Draw("HIST")
    h_rat.Draw("P same")
    h_rat_pow.Draw("P same")
    h_rat_sher.Draw("P same")
    h_rat_dyturbo.Draw("P same")
    line.Draw("same")


    c_1.cd()

    h_madgraph.GetYaxis().SetRangeUser(0.0004, 20)
    h_madgraph.GetXaxis().SetRangeUser(0,11)

    h_madgraph.Draw("AP")
    h_sherpa.Draw("P same")
    h_powheg.Draw("P same")
    h_dyturbo.Draw("P same")

    leg = ROOT.TLegend(0.68, 0.62, 0.90, 0.85)
    leg.SetTextSize(0.035)
    leg.SetFillStyle(0)
    leg.SetBorderSize(0)
    leg.AddEntry(h_madgraph, "MadGraph5_aMC", "pe")
    leg.AddEntry(h_sherpa, "Sherpa2.2.11", "pe")
    leg.AddEntry(h_powheg, "Powheg+Pythia8", "pe")
    leg.AddEntry(h_dyturbo, "DYTurbo", "pe")
    leg.Draw("SAME")


    channel = r"pp \rightarrow \mu^{\pm} \nu"

    if doElec:
        channel = r"pp \rightarrow e^{\pm} \nu"

    plotter.ATLASLabel(0.2,0.8,"Internal")
    plotter.myText(0.2, 0.74, 1, 0.042, channel)


    c_1.Update()
    c_2.Update()

    c.Update()
    c.SaveAs(str(output_file+".pdf")) 

    c.SaveAs(str(output_file+".pdf)")) 
    

for doElec in [True, False]:
    makeMcPlot(doElec)