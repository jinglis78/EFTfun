from plottingUtils import Plotter
import ROOT

# Instantiate the Plotter class
plotter = Plotter()

# Convert strings to floats for calculations
sm = list(map(float, "1.7120839357376094 0.6714805960655215 0.3113219290971755 0.2136176899075505 0.09340336173772801 0.056681437417865 0.033143175765872 0.0122749744914475 0.0061793143395335 0.0029450053116304997 0.0011385518009775 0.000171846077137".split()))
cHq3 = list(map(float, "0.207215787275913 0.080938737798107 0.037815083441856 0.025814570538746 0.011371992975082 0.006879917407651 0.003973876918961 0.001480928235764 0.000754052750028 0.000353502264942 0.000136243950041 0.000021017861376".split()))
cHl3 = list(map(float, "-0.208016056725910 -0.081908486453756 -0.037624165207273 -0.025928816648736 -0.011482751876670 -0.006925668146059 -0.003995921558806 -0.001478239913786 -0.000753983133650 -0.000356130384519 -0.000136116482541 -0.000020747875145".split()))
clq3 = list(map(float, "1.928439080715179 1.176191270351410 0.788628906011581 0.760392010211944 0.487893760204315 0.411801621317863 0.355135291814804 0.196020007133484 0.143484711647034 0.103205502033234 0.066239800304174 0.020945655182004".split()))
cll1 = list(map(float, "0.206775748426025 0.081238144743722 0.037789544397096 0.025958470683281 0.011444459630907 0.006909044841986 0.004016707432314 0.001485633358576 0.000757026526957 0.000355984066222 0.000136482659822 0.000021000234465".split()))
cll1_quad = list(map(float, "0.006267718505114 0.0024624717188994998 0.001145459071267 0.0007869040127845 0.000346906192135 0.0002094284282065 0.00012175480514999999 4.50316820205e-05 2.29472589125e-05 1.0790272881e-05 4.1370808505e-06 6.365812905e-07".split()))
clq3_quad = list(map(float, "0.7759491205215455 0.717217057943344 0.6687430143356325 0.907678037881851 0.804537534713745 0.94056236743927 1.174615204334259 0.943727970123291 0.980493575334549 1.0311167240142824 1.105755865573883 0.7312720119953156".split()))
cHl3_quad = list(map(float, "0.006305369315669 0.0024826764129104997 0.0011405032128095 0.0007859451870900001 0.000348074565409 0.0002099360572175 0.0001211242561115 4.4808091843e-05 2.28541957765e-05 1.079455933e-05 4.1259904715e-06 6.28875341e-07".split()))
cHq3_quad = list(map(float, "0.006281300680711499 0.002453457796946 0.0011461215326565 0.0007824799686205 0.00034470290120199997 0.0002085402738885 0.0001204501240865 4.4892951337e-05 2.28576063815e-05 1.07156911325e-05 4.129942454e-06 6.370456165e-07".split()))

def makeImpactPlot(doQuad):
    # Create histograms for each coefficient
    h_cHq3 = ROOT.TH1F("h_cHq3", "cHq3 Effects;Bin;Effect", len(sm), 0, len(sm))
    h_clq3 = ROOT.TH1F("h_clq3", "clq3 Effects;Bin;Effect", len(sm), 0, len(sm))
    h_cHl3 = ROOT.TH1F("h_cHl3", "cHl3 Effects;Bin;Effect", len(sm), 0, len(sm))
    h_cll1 = ROOT.TH1F("h_cll1", "cll1 Effects;Bin;Effect", len(sm), 0, len(sm))

    # Fill histograms with respective SMEFT effects
    for i, sm_effect in enumerate(sm):
        # Calculate effects
        cHq3_effect = cHq3[i] * 1 + sm_effect
        clq3_effect = clq3[i] * 0.01 + sm_effect
        cHl3_effect = cHl3[i] * 1 + sm_effect
        cll1_effect = cll1[i] * 1 + sm_effect

        if doQuad: 
            cHq3_effect = cHq3[i] * 1 + cHq3_quad[i] + sm_effect
            clq3_effect = clq3[i] * 0.01 + clq3_quad[i] * 0.01 * 0.01 + sm_effect
            cHl3_effect = cHl3[i] * 1 + cHl3_quad[i] + sm_effect
            cll1_effect = cll1[i] * 1 + cll1_quad[i] + sm_effect
            

        # Fill histograms
        h_cHq3.SetBinContent(i + 1, cHq3_effect / sm_effect )
        h_clq3.SetBinContent(i + 1, clq3_effect/sm_effect)
        h_cHl3.SetBinContent(i + 1, cHl3_effect/sm_effect)
        h_cll1.SetBinContent(i + 1, cll1_effect/sm_effect)

    # Draw histograms
    canvas = ROOT.TCanvas("canvas", "Effects", 800, 600)
    canvas.SetRightMargin(0.1)
    h_cHq3.SetLineColor(ROOT.kRed)
    h_clq3.SetLineColor(ROOT.kBlue)
    h_cHl3.SetLineColor(ROOT.kMagenta)
    h_cll1.SetLineColor(ROOT.kGreen)

    h_cHq3.SetLineStyle(1)
    h_clq3.SetLineStyle(2)
    h_cHl3.SetLineStyle(1)
    h_cll1.SetLineStyle(2)

    h_cHq3.SetLineWidth(4)
    h_clq3.SetLineWidth(4)
    h_cHl3.SetLineWidth(4)
    h_cll1.SetLineWidth(4)

    labels = plotter.labels
    for i in range(1, 13):
        h_cHq3.GetXaxis().SetBinLabel(i, labels[i-1])

    h_cHq3.SetMaximum(4)
    h_cHq3.SetMinimum(0)
    h_cHq3.GetXaxis().SetTitle("m_{T} [GeV]")
    h_cHq3.GetYaxis().SetTitle("#frac{SMEFT cross section}{SM cross section}")

    h_cHq3.Draw("HIST")
    h_clq3.Draw("HIST SAME")
    h_cHl3.Draw("HIST SAME")
    h_cll1.Draw("HIST SAME")

    # Add a dashed line at y=0 for reference
    line = ROOT.TLine(0, 1, 12, 1)
    line.SetLineStyle(ROOT.kDashed)
    line.SetLineColor(ROOT.kBlack)
    line.Draw()

    # Create a legend for the histograms
    legend = ROOT.TLegend(0.65, 0.64, 0.95, 0.94)
    legend.SetTextSize(0.045)
    legend.SetBorderSize(0)
    legend.SetFillStyle(0)

    legend.AddEntry(h_cHq3, r"c^{(3)}_{Hq} = 1", "l")
    legend.AddEntry(h_clq3, r"c^{(3)}_{lq} = 0.01", "l")
    legend.AddEntry(h_cHl3, r"c^{(3)}_{Hl} = 1", "l")
    legend.AddEntry(h_cll1, r"c^{(1)}_{ll} = 1", "l")
    legend.Draw()

    channel = r"pp \rightarrow l^{\pm} \nu"
        
    sampletext = "Linear"

    if doQuad: 
        sampletext = "Linear+Quadratic"

    plotter.ATLASLabel(0.2,0.88,"Internal")
    plotter.myText(0.2, 0.82, 1, 0.045, sampletext)
    plotter.myText(0.2, 0.76, 1, 0.045, channel)

    filename = "impact_lin.pdf"
    if doQuad:
        filename = "impact_linquad.pdf"
        
    canvas.SaveAs(plotter.outdir+filename)

for doQuad in [True, False]:
    makeImpactPlot(doQuad)