from plottingUtils import Plotter
import ROOT
import math

# Instantiate the Plotter class
plotter = Plotter()


doElec = False
doComb = True

def evaluate(lin_comb, scale_effects, order):
    # Initialize results with 12 zeros
    results = [0] * 12
    #print ("lin_comb: ", lin_comb)
    for i, num in enumerate(lin_comb):
        # Convert the `num` to float
        num = float(num)
        
        #print ("num: ", num)
        
        # Get scale effect for the current order and split into a list of floats
        scale_effect = list(map(float, scale_effects[order[i]].split(" ")))
        
       
        #print ("scale_effect: ", scale_effect)
        
        # Multiply each element of scale_effect by num and add to results
        for j in range(12):
            results[j] += num * scale_effect[j]
        ##print ("results: ", results)
    return results


def makePcaPlot(doElec, doComb):

    # _______ muon _______
    scale_effects = {
        "scaleMuR05MuF05" : "0.031861 0.040155 0.043241 0.046058 0.047015 0.046169 0.048263 0.043560 0.045644 0.056643 0.060909 0.067769",
        "scaleMuR05MuF1" : "0.066688 0.070998 0.072594 0.075412 0.079313 0.080926 0.082411 0.084822 0.086752 0.098786 0.105632 0.113284",
        "scaleMuR1MuF05" : "-0.031534 -0.025693 -0.022657 -0.019557 -0.016075 -0.017282 -0.017108 -0.025166 -0.013533 -0.009628 -0.015956 -0.016567",
        "scaleMuR1MuF2" : "0.010811 0.014187 0.015656 0.016938 0.017164 0.015994 0.015855 0.014397 0.015361 0.018314 0.012365 0.011617",
        "scaleMuR2MuF1" : "-0.036378 -0.039990 -0.042326 -0.044122 -0.044627 -0.046038 -0.049586 -0.053465 -0.055960 -0.053777 -0.061554 -0.067727",
        "scaleMuR2MuF2" : "-0.028124 -0.029442 -0.031521 -0.031757 -0.032991 -0.034834 -0.040494 -0.041208 -0.049115 -0.049004 -0.058727 -0.073725"
    }
    mu0 = "0.4016167756971949 0.7147259549653193 -0.2381748917357987 0.14302054201819492 -0.40216787655898417 -0.2982442276876482"
    mu1 = "0.43560016075839264 -0.011092141413534552 0.879181035202794 0.18851718732152822 -0.04039111003980939 0.0" 
    mu2 = "0.46059259681644904 -0.021322867999983876 -0.3015910734804061 0.3733677314143928 0.20026632550291562 0.718980219104185" 
    mu3 = "-0.05742776251932391 0.5706541862981722 0.12728144908730493 -0.2640258233517302 0.7643066198758092 0.03132155628456501" 
    mu4 = "0.5752377223435925 -0.40291768996644456 -0.2511019995525074 -0.09337256002234859 0.37582411719857445 -0.5419819938822484" 
    mu5 = "-0.3203373013300255 0.02449989200948412 -0.010457721407341867 0.852159100376351 0.266673193903511 -0.31525335847561536" 
    order = ["scaleMuR05MuF05", "scaleMuR05MuF1", "scaleMuR1MuF05", "scaleMuR1MuF2", "scaleMuR2MuF1", "scaleMuR2MuF2"]
    eigenvalues=["0.0843", "0.991", "2.16", "6.54", "7.45", "17.8"]

    # ______electron_______
    if doElec:
        scale_effects = {
            "scaleMuR05MuF05" : "0.031609 0.039574 0.043626 0.045709 0.047449 0.045826 0.048197 0.045883 0.049521 0.056268 0.052400 0.074672",
            "scaleMuR05MuF1" : "0.066405 0.070963 0.072870 0.075125 0.080207 0.080206 0.083384 0.084667 0.087428 0.097703 0.095595 0.121940",
            "scaleMuR1MuF05" : "-0.031726 -0.026050 -0.022864 -0.019254 -0.015824 -0.016905 -0.017538 -0.022848 -0.018200 -0.008896 -0.014841 -0.011450",
            "scaleMuR1MuF2" : "0.011241 0.014111 0.015639 0.016775 0.017297 0.015942 0.016837 0.014272 0.015802 0.020889 0.011545 0.011523",
            "scaleMuR2MuF1" : "-0.036556 -0.040325 -0.042332 -0.044442 -0.044423 -0.047402 -0.049871 -0.054065 -0.056162 -0.053663 -0.062991 -0.066939",
            "scaleMuR2MuF2" : "-0.028074 -0.029756 -0.031828 -0.032047 -0.032738 -0.036458 -0.040352 -0.043399 -0.049422 -0.049046 -0.060250 -0.068441"
        }
        mu0 = "0.3915027478297554 0.7125483412953186 -0.24822825766659978 0.1396297135196778 -0.40555014746702694 -0.3056400053113639"
        mu1 = "0.4027885247205971 -0.01451110257529434 0.8964052875277987 0.14948501398853933 -0.0945898942314627 -0.05210926261026589" 
        mu2 = "0.5019685926028484 0.01600222296325157 -0.21976982612164914 0.3637741303503819 0.23266663359760809 0.7162452820962871" 
        mu3 = "-0.46686686451621556 0.6941736234756275 0.28124246591552454 -0.026839423163178493 0.36728641654929367 0.2923034728427238" 
        mu4 = "0.28132979541588576 0.027223146566375582 -0.08611396883873428 0.0813799602257103 0.79484755760706 -0.5237284536025095" 
        mu5 = "-0.3679772835948257 -0.09586637295588887 0.0 0.9047134865473403 -0.07593602945871145 -0.17643577863873516" 
        order = ["scaleMuR05MuF05", "scaleMuR05MuF1", "scaleMuR1MuF05", "scaleMuR1MuF2", "scaleMuR2MuF1", "scaleMuR2MuF2"]
        eigenvalues=["0.0347", "0.442", "1.49", "2.98", "6.25", "11.4"]

    # ______combined_______
    if doComb:
        scale_effects = {
            "scaleMuR05MuF05" : "0.03173 0.03986 0.04343 0.04588 0.04723 0.04600 0.04823 0.04472 0.04758 0.05646 0.05665 0.07122",
            "scaleMuR05MuF1" : "0.06655 0.07098 0.07273 0.07527 0.07976 0.08057 0.08290 0.08474 0.08709 0.09824 0.10061 0.11761",
            "scaleMuR1MuF05" : "-0.03163 -0.02587 -0.02276 -0.01941 -0.01595 -0.01709 -0.01732 -0.02401 -0.01587 -0.00926 -0.01540 -0.01401",
            "scaleMuR1MuF2" : "0.01103 0.01415 0.01565 0.01686 0.01723 0.01597 0.01635 0.01433 0.01558 0.01960 0.01196 0.01157",
            "scaleMuR2MuF1" : "-0.03647 -0.04016 -0.04233 -0.04428 -0.04452 -0.04672 -0.04973 -0.05377 -0.05606 -0.05372 -0.06227 -0.06733",
            "scaleMuR2MuF2" : "-0.02810 -0.02960 -0.03167 -0.03190 -0.03286 -0.03565 -0.04042 -0.04230 -0.04927 -0.04902 -0.05949 -0.07108"
        }
        mu0 = "0.3752332653697302 0.7037717073194982 -0.25828691506403983 0.11348092225343914 -0.4229519588964685 -0.32469519675138186"
        mu1 = "0.5237114348703317 0.17241951941561218 0.713613082305048 0.2929227258835238 0.28209111002350545 0.14620223452570444" 
        mu2 = "0.27827287156686126 0.044914743749945266 -0.5218731433187772 0.2481001885816606 0.12702717377623193 0.7553182710450981" 
        mu3 = "-0.3330871015080616 0.6142481592284684 -0.05026284390470885 -0.2892441549686542 0.6513059768053213 0.03693469385473104" 
        mu4 = "0.3712035953198469 -0.2900604896734671 -0.3860950200303422 0.1894354317193728 0.5483914860313134 -0.5407258398832444" 
        mu5 = "-0.5087007947592248 0.10735356329653109 0.0 0.8486969517042866 0.021626169309344127 -0.09457540286843309" 
        order = ["scaleMuR05MuF05", "scaleMuR05MuF1", "scaleMuR1MuF05", "scaleMuR1MuF2", "scaleMuR2MuF1", "scaleMuR2MuF2"]
        eigenvalues=["0.533", "0.895", "1.18", "4.41", "9.66", "15.8"]

    # Prepare a canvas for plotting
    canvas = ROOT.TCanvas(f"canvas_pca", "pca", 800, 600)
    canvas.SetBottomMargin(0.18)
    canvas.SetLeftMargin(0.18)
    canvas.SetRightMargin(0.1)

    histograms = []

    # Loop over each mu vector
    for i,vector in enumerate([mu0, mu1, mu2, mu3, mu4, mu5]):
        # Split vector string into list of numbers
        lin_comb = vector.split(" ")
        
        norm = 0
        
        
        #print ("norm = ", math.sqrt(norm))
        
        # Evaluate the linear combination with scale effects
        res = evaluate(lin_comb, scale_effects, order)
        
        # #print the result
        print("{"+"sm"+"} " +f"mu{i}"+" = {rel lin keepnorm} " + " ".join(f"{uncertainty:.4f}" for uncertainty in res))
        
        hist = ROOT.TH1F(f"hist_mu{i}", f"mu{i}", 12, 0, 12)
        
        for i in range(12):
            hist.SetBinContent(i + 1, res[i]*100)
            
        col = i+1
        if col == 5:
            col = 7
        hist.SetLineColor(col)
        
        hist.SetLineWidth(2)
        hist.SetStats(0)
        histograms.append(hist)
        

    if histograms:
        histograms[0].GetXaxis().SetTitle("m_{T} [GeV]")
        histograms[0].GetYaxis().SetTitle("#frac{#sigma - #sigma_{nominal}}{#sigma_{nominal}}  [%]")
        histograms[0].GetXaxis().SetTitleOffset(1.4)
        histograms[0].GetXaxis().SetLabelOffset(0.01)

        # Set y-axis range based on plot type
        histograms[0].SetMaximum(35)
        histograms[0].SetMinimum(-5)
        
        # Set custom bin labels for the x-axis
        for i in range(1, 13):
            histograms[0].GetXaxis().SetBinLabel(i, plotter.labels[i-1])

        # Draw the histograms on the same canvas
        histograms[0].Draw("HIST")
        for j,hist in enumerate(histograms[1:]):
            col = j+2
            if col == 5:
                col = 7
            hist.SetLineColor(col)
            hist.Draw("HIST SAME")
            
        hist_MuR05MuF1 = ROOT.TH1F(f"hist_scaleMuR05MuF1", "scaleMuR05MuF1", 12, 0, 12)
        
        nom_effects = scale_effects["scaleMuR05MuF1"].split(" ")

        for i in range(12):
            hist_MuR05MuF1.SetBinContent(i + 1, float(nom_effects[i])*100)

        hist_MuR05MuF1.SetLineColor(9)

        hist_MuR05MuF1.SetLineWidth(2)
        hist_MuR05MuF1.SetStats(0)
        hist_MuR05MuF1.Draw("HIST SAME")

        # Add a dashed line at y=0 for reference
        line = ROOT.TLine(0, 0, 12, 0)
        line.SetLineStyle(ROOT.kDashed)
        line.SetLineColor(ROOT.kBlack)
        line.Draw()

        # Create a legend for the histograms
        legend = ROOT.TLegend(0.6, 0.65, 0.9, 0.9)
        legend.SetTextSize(0.04)
        legend.SetBorderSize(0)
        legend.SetFillStyle(0)

        for i, hist in enumerate(histograms):
            legname = "mu"+str(i)+f" ({eigenvalues[i]})"
            legend.AddEntry(hist, legname, "l")
            
        legend.AddEntry(hist_MuR05MuF1, "MuR05MuF1", "l")

        legend.Draw()
        
        mc = "Sherpa2.2.11"
        channel = r"pp \rightarrow \mu^{\pm} \nu"
        if doComb:
            channel = r"pp \rightarrow l^{\pm} \nu"
        if doElec:
            channel = r"pp \rightarrow e^{\pm} \nu"
        plotter.ATLASLabel(0.25,0.88,"Internal")
        plotter.myText(0.25, 0.83, 1, 0.042, mc)
        plotter.myText(0.25, 0.78, 1, 0.042, channel)

        # Update and save the canvas
        canvas.Update()
        filename = "pca_muon"
        if doComb:
            filename = "pca_comb"
        if doElec:
            filename = "pca_elec"
        canvas.SaveAs(plotter.outdir+filename+".pdf")


makePcaPlot(False, False)
makePcaPlot(True, False)
makePcaPlot(False, True)