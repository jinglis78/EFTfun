import ROOT

class Plotter:
    def __init__(self):
            
        # Bin labels
        self.labels = [
            "200-250", "250-300", "300-350", "350-425", "425-500",
            "500-600", "600-750", "750-900", "900-1100", "1100-1400",
            "1400-2000", "2000-5000"
        ]
        
        # Results folder
        self.results_folder = "u35_DYTurbo_27-02-25_data"
        
        # Set up ROOT styles and macros
        ROOT.gROOT.SetBatch()
        self.load_styles()
        
        # Where to save the plots
        self.outdir = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/eft_fun_top/eft-fun/plotting/plots/"

        
    def load_styles(self):
        ROOT.gROOT.LoadMacro("AtlasStyle.C")
        ROOT.gROOT.LoadMacro("AtlasUtils.C")
        ROOT.gROOT.LoadMacro("AtlasLabels.C")
        if hasattr(ROOT, "SetAtlasStyle"):
            ROOT.SetAtlasStyle()
        else:
            print("SetAtlasStyle is not defined in AtlasStyle.C")

    def myText(self, x, y, color, size, text):
        l = ROOT.TLatex()
        l.SetTextSize(size)
        l.SetNDC()
        l.SetTextColor(color)
        l.DrawLatex(x, y, text)

    def ATLASLabel(self, x, y, text=None, color=ROOT.kBlack, tsize=0.045):
        l = ROOT.TLatex()
        l.SetNDC()
        l.SetTextFont(72)
        l.SetTextColor(color)
        l.SetTextSize(tsize)

        delx = 0.115 * 696 * ROOT.gPad.GetWh() / (472 * ROOT.gPad.GetWw())
        l.DrawLatex(x, y, "ATLAS")
        
        if text:
            p = ROOT.TLatex()
            p.SetNDC()
            p.SetTextFont(42)
            p.SetTextColor(color)
            p.SetTextSize(tsize)
            p.DrawLatex(x + delx, y, text)