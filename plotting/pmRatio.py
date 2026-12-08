from plottingUtils import Plotter
import ROOT 
import math
from array import array

# Instantiate the Plotter class
plotter = Plotter()

def make_ratio(root_filename):
    # Open the ROOT file containing the combined histograms
    file = ROOT.TFile.Open(root_filename+".root")
    
    outname = root_filename.replace("/eos/user/j/jinglis/SMEFTgen/python/", "")

        
    labels = ["200-250", "250-300", "300-350", "350-425", "425-500", "500-600", "600-750", "750-900", "900-1100", "1100-1400", "1400-2000", "2000-5000"]

    # Define channels, charges, and operators
    channels = ["el", "mu"]
    charges = ["plus", "minus", "inc"]
    operators = ["cll1", "clq3", "cHl3", "cHq3"]
    
    # Create a canvas for the plots
    x1 = 0.06
    x2 = 0.9
    y1 = 0.02
    y2 = 0.94
    gap = 0.02

    aScale = (y2-y1)/(y1-gap-x1)

    c2n = "c top"
    c1n = "c bottom"

    c = ROOT.TCanvas("c","c",800, 600)
    c.SetLogy()
    c.Draw()
    c_2 = ROOT.TPad("c top", "c top", x1, x1, x2, y2)
    c_2.Draw()
    c_2.SetFillStyle(0)

    # Helper function to rebin the histogram by removing the final bin
    def rebin_remove_last_bin(hist):
        nbins = hist.GetNbinsX()  # Get the number of bins
        
        xbins = [hist.GetBinLowEdge(i) for i in range(1, nbins+1)]  # Exclude last bin edge
        #xbins.append(hist.GetBinWidth(nbins - 1))  # Add the upper edge of the second-to-last bin
        new_hist = ROOT.TH1F(f"{hist.GetName()}_rebinned", hist.GetTitle(), nbins-1, 0, nbins-1)
        for i in range(1, nbins):  # Exclude the last bin
            new_hist.SetBinContent(i, hist.GetBinContent(i))
            new_hist.SetBinError(i, hist.GetBinError(i))
        return new_hist

    # Loop over channels and charges
    for channel in channels:
        for charge in charges:
            
            outname = f"{channel}_{charge}"
            
            if "quad" in root_filename:
                outname = f"{channel}_{charge}_quad"
            
            hist_SM_name = f"hist_mt_{channel}_{charge}_SM_comb"
            # Get the denominator histogram (SM prediction)
            hist_SM = file.Get(hist_SM_name)
            if not hist_SM:
                print(f"Warning: Histogram {hist_SM_name} not found!")
                continue
            
            # Rebin the SM histogram by removing the final bin
            hist_SM_rebinned = rebin_remove_last_bin(hist_SM)
            
            base = hist_SM_rebinned.Clone()
            base.SetMarkerColor(0)
            base.SetLineColor(0)
            
            base.SetTitle(f"{channel}_{charge}")
            if charge == "inc":
                base.SetTitle(f"{channel}_\pm")
                
            base.GetYaxis().SetTitle(r"\sigma_{SMEFT} / \sigma_{SM}")
            base.GetXaxis().SetTitle("m_{T} [GeV]")
            base.GetYaxis().SetNdivisions(505)
            base.SetMinimum(0.5)
            base.SetMaximum(2)
            
            base.GetXaxis().SetLabelSize(0.04)
            
            for i in range(1, 13):
                #print (labels[i-1])
                base.GetXaxis().SetBinLabel(i, labels[i-1])
            
            base.SetStats(0)
            
            c_2.cd()
            
            base.Draw("E")
            line = ROOT.TLine(0, 1.0, base.GetXaxis().GetXmax(), 1.0)
            line.SetLineColor(ROOT.kBlack)
            line.SetLineStyle(7)
        
            line.Draw("same")
            
            
            leg = ROOT.TLegend(0.68,0.68,0.90,0.9)
            leg.SetTextSize(0.035)
            leg.SetFillStyle(0)
            leg.SetBorderSize(0)
            
            hists = {
                "cll1": None,
                "clq3": None, 
                "cHl3": None, 
                "cHq3": None
            }
        
            for i, op in enumerate(operators):
                # Get the numerator histogram
                hist_name = f"hist_mt_{channel}_{charge}_{op}_comb"
                hist = file.Get(hist_name)
                
                if "quad" in root_filename:
                    hist_quad = file.Get(f"hist_mt_{channel}_{charge}_{op}_comb_quad")
                    hist.Add(hist_quad)
                
                if op == "clq3":
                    if "quad" in root_filename:
                        hist.Scale(1/5000)
                    else:
                        hist.Scale(1/200)
                
                if not hist:
                    print(f"Warning: Histogram {hist_name} not found!")
                    continue
                
                hist_rebinned = rebin_remove_last_bin(hist)

                # Clone the histogram for the ratio calculation
                hists[op] = hist_rebinned.Clone(f"{hist_name}_ratio")
                

                # Add and divide to calculate the ratio
                hists[op].Add(hist_SM_rebinned)  # Subtract SM histogram
                hists[op].Divide(hist_SM_rebinned)  # Divide by SM histogram
                
                hists[op].SetLineColor(i+1)
                hists[op].SetMarkerColor(i+1)
                
                
                if op == "clq3":
                    if "quad" in root_filename:
                        leg.AddEntry(hists[op],op+"=0.0002",'pe')
                    else:
                        leg.AddEntry(hists[op],op+"=0.005",'pe')
                else:
                    leg.AddEntry(hists[op],op+"=1",'pe')
            
                # Plot the rati
                print (i, op)
                
                hists[op].Draw("hist e same")
            
            leg.Draw("same")
            
            channel_name = ""
            if channel == "el":
                channel_name = r"pp \rightarrow e^{\pm} \nu"
                if charge == "plus":
                    channel_name = r"pp \rightarrow e^{+} \nu"
                elif charge == "minus":
                    channel_name = r"pp \rightarrow e^{-} \nu"
                
            elif channel == "mu":
                channel_name = r"pp \rightarrow \mu^{\pm} \nu"
                if charge == "plus":
                    channel_name = r"pp \rightarrow \mu^{+} \nu"
                elif charge == "minus":
                    channel_name = r"pp \rightarrow \mu^{-} \nu"
            

            plotter.ATLASLabel(0.23,0.85,"Internal")
            plotter.myText(0.23, 0.78, 1, 0.042, channel_name)
            
            if "quad" in root_filename:
                plotter.myText(0.23, 0.71, 1, 0.042, "Linear+Quadratic")
            else:
                plotter.myText(0.23, 0.71, 1, 0.042, "Linear")
                            
            c.SaveAs(str(plotter.outdir+outname+".pdf")) 
            

    # Close the ROOT file
    file.Close()
    

direc = "/eos/user/j/jinglis/SMEFTgen/python/"

for i in ["EFT_effects_pm", "EFT_effects_pm_quad"]:
    make_ratio(direc+i)

