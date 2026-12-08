from plottingUtils import Plotter
import ROOT 
import re

# Instantiate the Plotter class
plotter = Plotter()

# Where pulls_each is stored "
directory = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/eft_fun_top/eft-fun/results/"+plotter.results_folder+"/"
directory_data = "/eos/user/j/jinglis/MadGraph/MG5_aMC_v3_4_2/DrellYanCC/eft_fun_top/eft-fun/results/"+plotter.results_folder+"_data/"

# If you want to do pulls_all
doAll = False

# Define file names
files = {
    "comb": {"lin_quad": directory + "mt_elmu.root", "lin": directory + "mt_elmu_lin.root"},
    "el": {"lin_quad": directory + "mt_el.root", "lin": directory + "mt_el_lin.root"},
    "mu": {"lin_quad": directory + "mt_mu.root", "lin": directory +  "mt_mu_lin.root"}
}

files_data = {
    "comb": {"lin_quad": directory_data + "mt_elmu.root", "lin": directory_data + "mt_elmu_lin.root"},
    "el": {"lin_quad": directory_data + "mt_el.root", "lin": directory_data + "mt_el_lin.root"},
    "mu": {"lin_quad": directory_data + "mt_mu.root", "lin": directory_data +  "mt_mu_lin.root"}
}


# Define Wilson coefficients and their order on the y-axis
wilson_coefficients = ["clq3", "cll1", "cHl3", "cHq3"]
n_coeffs = len(wilson_coefficients)

# Open files and retrieve the pulls
def get_pulls(file_name):
    print (file_name)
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
pulls_data = {coeff: {"comb": {}, "el": {}, "mu": {}} for coeff in wilson_coefficients}

# old::: pulls_68 = {'clq3': {'comb': {'lin_quad': {'value': 0.0, 'err_low': 0.002862532101567335, 'err_high': 0.002937069101990862}, 'lin': {'value': 0.0, 'err_low': 0.0027642846447214716, 'err_high': 0.003040091939500565}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.00338760163076118, 'err_high': 0.0034286126766878526}, 'lin': {'value': 0.0, 'err_low': 0.0032541104337770045, 'err_high': 0.0035662603519432475}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.004030199772488433, 'err_high': 0.004008620991809632}, 'lin': {'value': 0.0, 'err_low': 0.003848612999403761, 'err_high': 0.004190869423295508}}}, 'cll1': {'comb': {'lin_quad': {'value': -2.1324727981664184e-07, 'err_low': 0.006062043384180727, 'err_high': 0.006178329318177648}, 'lin': {'value': 3.176416021233308e-07, 'err_low': 0.006006229840453406, 'err_high': 0.006236318871538025}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008386258336144644, 'err_high': 0.008589869884987071}, 'lin': {'value': 0.0, 'err_low': 0.008277775423547393, 'err_high': 0.008704288355129486}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.006865856437572613, 'err_high': 0.0070041564335228184}, 'lin': {'value': 0.0, 'err_low': 0.006792495977541311, 'err_high': 0.007080092720346775}}}, 'cHl3': {'comb': {'lin_quad': {'value': 2.167777153090356e-06, 'err_low': 0.006139246712063931, 'err_high': 0.0060153465500642}, 'lin': {'value': -4.51418292186645e-07, 'err_low': 0.006192341057046302, 'err_high': 0.005964650011398601}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008513386904265004, 'err_high': 0.008311865566115522}, 'lin': {'value': 0.0, 'err_low': 0.008629132533962832, 'err_high': 0.00820286976629064}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.006991212830204317, 'err_high': 0.00685189261680078}, 'lin': {'value': 0.0, 'err_low': 0.007066888906205769, 'err_high': 0.0067794273746672445}}}, 'cHq3': {'comb': {'lin_quad': {'value': -2.4510495359209016e-06, 'err_low': 0.0060776729996024235, 'err_high': 0.006202964542430321}, 'lin': {'value': -3.7437279411278726e-06, 'err_low': 0.006017917539929445, 'err_high': 0.006264918420959731}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008378895346049402, 'err_high': 0.008581607359377607}, 'lin': {'value': 0.0, 'err_low': 0.00827088271784137, 'err_high': 0.00869524371918203}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.006905012837660234, 'err_high': 0.007044163195332651}, 'lin': {'value': 0.0, 'err_low': 0.006830893805130995, 'err_high': 0.0071209705572114305}}}}
# pulls_68 = {'clq3': {'comb': {'lin_quad': {'value': 0.0, 'err_low': 0.002862532101567335, 'err_high': 0.002937069101990862}, 'lin': {'value': 0.0, 'err_low': 0.0027642846447214716, 'err_high': 0.003040091939500565}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.0033790237167335042, 'err_high': 0.0034191933608156157}, 'lin': {'value': 0.0, 'err_low': 0.003246264045526823, 'err_high': 0.003556044408781074}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.004030199772488433, 'err_high': 0.004008620991809632}, 'lin': {'value': 0.0, 'err_low': 0.003848612999403761, 'err_high': 0.004190869423295508}}}, 'cll1': {'comb': {'lin_quad': {'value': -2.1324727981664184e-07, 'err_low': 0.006062043384180727, 'err_high': 0.006178329318177648}, 'lin': {'value': 3.176416021233308e-07, 'err_low': 0.006006229840453406, 'err_high': 0.006236318871538025}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008262983381789392, 'err_high': 0.008457235693670212}, 'lin': {'value': 0.0, 'err_low': 0.008156799825528683, 'err_high': 0.008568522195400038}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.006865856437572613, 'err_high': 0.0070041564335228184}, 'lin': {'value': 0.0, 'err_low': 0.006792495977541311, 'err_high': 0.007080092720346775}}}, 'cHl3': {'comb': {'lin_quad': {'value': 2.167777153090356e-06, 'err_low': 0.006139246712063931, 'err_high': 0.0060153465500642}, 'lin': {'value': -4.51418292186645e-07, 'err_low': 0.006192341057046302, 'err_high': 0.005964650011398601}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008357504173475088, 'err_high': 0.008165288958068952}, 'lin': {'value': 0.0, 'err_low': 0.008465112021875842, 'err_high': 0.00806195506378198}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.006991212830204317, 'err_high': 0.00685189261680078}, 'lin': {'value': 0.0, 'err_low': 0.007066888906205769, 'err_high': 0.0067794273746672445}}}, 'cHq3': {'comb': {'lin_quad': {'value': -2.4510495359209016e-06, 'err_low': 0.0060776729996024235, 'err_high': 0.006202964542430321}, 'lin': {'value': -3.7437279411278726e-06, 'err_low': 0.006017917539929445, 'err_high': 0.006264918420959731}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008251031717962648, 'err_high': 0.008445014518011225}, 'lin': {'value': 0.0, 'err_low': 0.008146074362064073, 'err_high': 0.008554955101846678}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.006905012837660234, 'err_high': 0.007044163195332651}, 'lin': {'value': 0.0, 'err_low': 0.006830893805130995, 'err_high': 0.0071209705572114305}}}}

#data 
# OLD____pulls_68 = {'clq3': {'comb': {'lin_quad': {'value': -0.0014076213449359942, 'err_low': 0.002741605705233891, 'err_high': 0.002802069719375456}, 'lin': {'value': -0.0013620024365385008, 'err_low': 0.002455577753624896, 'err_high': 0.0027103972988035624}}, 'el': {'lin_quad': {'value': -0.002041911312392397, 'err_low': 0.0031410381367413314, 'err_high': 0.0031366881439168037}, 'lin': {'value': -0.0019759524929175987, 'err_low': 0.0027268972591103736, 'err_high': 0.002962401289453195}}, 'mu': {'lin_quad': {'value': -0.000780432802276465, 'err_low': 0.004061066805615111, 'err_high': 0.004012502280907491}, 'lin': {'value': -0.0007466728124805311, 'err_low': 0.0036942839449001985, 'err_high': 0.004003373198693894}}}, 'cll1': {'comb': {'lin_quad': {'value': 0.0025237976115909076, 'err_low': 0.006167244522664891, 'err_high': 0.006286270201502657}, 'lin': {'value': 0.00254286511409191, 'err_low': 0.006202297502095645, 'err_high': 0.006444052089643897}}, 'el': {'lin_quad': {'value': 0.0005833516271991357, 'err_low': 0.008470986218532876, 'err_high': 0.008681351719030384}, 'lin': {'value': 0.0005845706686272934, 'err_low': 0.00838556517289213, 'err_high': 0.00882021096563837}}, 'mu': {'lin_quad': {'value': 0.001391151326453155, 'err_low': 0.006945561601973967, 'err_high': 0.007086584941136513}, 'lin': {'value': 0.001397159347742445, 'err_low': 0.006929782003331087, 'err_high': 0.007223769954975866}}}, 'cHl3': {'comb': {'lin_quad': {'value': -0.002472462246333862, 'err_low': 0.0062419498803677476, 'err_high': 0.006121997954616312}, 'lin': {'value': -0.0024909573092656958, 'err_low': 0.006395830343997128, 'err_high': 0.006155932267079015}}, 'el': {'lin_quad': {'value': -0.0007936086678307675, 'err_low': 0.00858901096721966, 'err_high': 0.008394418195276282}, 'lin': {'value': -0.0007942263545157857, 'err_low': 0.008755789169112444, 'err_high': 0.008327492708048157}}, 'mu': {'lin_quad': {'value': -0.0013896750841161066, 'err_low': 0.007073147428071206, 'err_high': 0.006931655123718338}, 'lin': {'value': -0.0013955323092091022, 'err_low': 0.007210140302736463, 'err_high': 0.006915730285845943}}}, 'cHq3': {'comb': {'lin_quad': {'value': 0.002557603362279224, 'err_low': 0.00618625214723646, 'err_high': 0.006310018088723254}, 'lin': {'value': 0.0025782357653804412, 'err_low': 0.006224531954145755, 'err_high': 0.006467895876046828}}, 'el': {'lin_quad': {'value': 0.0006650087141156292, 'err_low': 0.008464413209358724, 'err_high': 0.008673010619166522}, 'lin': {'value': 0.0006665985162612742, 'err_low': 0.008385861889640507, 'err_high': 0.008818155439905813}}, 'mu': {'lin_quad': {'value': 0.001409822514701773, 'err_low': 0.0069867267563786875, 'err_high': 0.007128098140268122}, 'lin': {'value': 0.0014158424269282933, 'err_low': 0.006970909962549352, 'err_high': 0.007267625440656698}}}}

# if "data" in plotter.results_folder:
#     pulls_68 = {'clq3': {'comb': {'lin_quad': {'value': -0.0014076213449359942, 'err_low': 0.002741605705233891, 'err_high': 0.002802069719375456}, 'lin': {'value': -0.0013620024365385008, 'err_low': 0.002455577753624896, 'err_high': 0.0027103972988035624}}, 'el': {'lin_quad': {'value': -0.002070909775013563, 'err_low': 0.0031369265873314282, 'err_high': 0.0031381499496382953}, 'lin': {'value': -0.0020034560897762566, 'err_low': 0.002704804960286328, 'err_high': 0.002968733543907876}}, 'mu': {'lin_quad': {'value': -0.000780432802276465, 'err_low': 0.004061066805615111, 'err_high': 0.004012502280907491}, 'lin': {'value': -0.0007466728124805311, 'err_low': 0.0036942839449001985, 'err_high': 0.004003373198693894}}}, 'cll1': {'comb': {'lin_quad': {'value': 0.0025237976115909076, 'err_low': 0.006167244522664891, 'err_high': 0.006286270201502657}, 'lin': {'value': 0.00254286511409191, 'err_low': 0.006202297502095645, 'err_high': 0.006444052089643897}}, 'el': {'lin_quad': {'value': 0.0017100580914245712, 'err_low': 0.00839850007773047, 'err_high': 0.008597218934250054}, 'lin': {'value': 0.0017178153449037836, 'err_low': 0.008373422121061494, 'err_high': 0.008798828720008745}}, 'mu': {'lin_quad': {'value': 0.001391151326453155, 'err_low': 0.006945561601973967, 'err_high': 0.007086584941136513}, 'lin': {'value': 0.001397159347742445, 'err_low': 0.006929782003331087, 'err_high': 0.007223769954975866}}}, 'cHl3': {'comb': {'lin_quad': {'value': -0.002472462246333862, 'err_low': 0.0062419498803677476, 'err_high': 0.006121997954616312}, 'lin': {'value': -0.0024909573092656958, 'err_low': 0.006395830343997128, 'err_high': 0.006155932267079015}}, 'el': {'lin_quad': {'value': -0.0017770402419262155, 'err_low': 0.008488906485302589, 'err_high': 0.008292906620537999}, 'lin': {'value': -0.0017903402462877693, 'err_low': 0.008691026489945916, 'err_high': 0.0082839566428693}}, 'mu': {'lin_quad': {'value': -0.0013896750841161066, 'err_low': 0.007073147428071206, 'err_high': 0.006931655123718338}, 'lin': {'value': -0.0013955323092091022, 'err_low': 0.007210140302736463, 'err_high': 0.006915730285845943}}}, 'cHq3': {'comb': {'lin_quad': {'value': 0.002557603362279224, 'err_low': 0.00618625214723646, 'err_high': 0.006310018088723254}, 'lin': {'value': 0.0025782357653804412, 'err_low': 0.006224531954145755, 'err_high': 0.006467895876046828}}, 'el': {'lin_quad': {'value': 0.0017406970372064734, 'err_low': 0.00838818979177228, 'err_high': 0.008585830518758405}, 'lin': {'value': 0.0017484431966431659, 'err_low': 0.00836457608700531, 'err_high': 0.008786964398194656}}, 'mu': {'lin_quad': {'value': 0.001409822514701773, 'err_low': 0.0069867267563786875, 'err_high': 0.007128098140268122}, 'lin': {'value': 0.0014158424269282933, 'err_low': 0.006970909962549352, 'err_high': 0.007267625440656698}}}}

for coeff in wilson_coefficients:
    for category in ["comb", "el", "mu"]:
        pulls[coeff][category]["lin_quad"] = get_pulls(files[category]["lin_quad"])[coeff]
        pulls[coeff][category]["lin"] = get_pulls(files[category]["lin"])[coeff]
        pulls_data[coeff][category]["lin_quad"] = get_pulls(files_data[category]["lin_quad"])[coeff]
        pulls_data[coeff][category]["lin"] = get_pulls(files_data[category]["lin"])[coeff]

for pull_type in ["lin_quad", "lin"]:
    for coeff in wilson_coefficients:
        coeff_latex = {
            "clq3": r"c^{(3)}_{lq}",
            "cll1": r"c^{(1)}_{ll}",
            "cHl3": r"c^{(3)}_{Hl}",
            "cHq3": r"c^{(3)}_{Hq}"
        }.get(coeff, coeff)  # Default to coeff if not found in dictionary
            
        row = [rf"\( {coeff_latex} / \Lambda^2 \)"]
        for category in ["el", "mu", "comb"]:
            pull = pulls[coeff][category][pull_type]
            x_val = pull["value"]
            x_err_low = pull["err_low"]
            x_err_high = pull["err_high"]
        

            if coeff == "clq3":
                limit_str = rf"\([{x_val-x_err_low:.4f}, {x_val+x_err_high:.4f}]\)"
            else:
                limit_str = rf"\([{(x_val-x_err_low)*100:.2f}, {(x_val+x_err_high)*100:.2f}]\)"
                
            row.append(limit_str)
        
        for category in ["el", "mu", "comb"]:
            pull = pulls_data[coeff][category][pull_type]
            x_val = pull["value"]
            x_err_low = pull["err_low"]
            x_err_high = pull["err_high"]
        

            if coeff == "clq3":
                limit_str = rf"\([{x_val-x_err_low:.4f}, {x_val+x_err_high:.4f}]\)"
            else:
                limit_str = rf"\([{(x_val-x_err_low)*100:.2f}, {(x_val+x_err_high)*100:.2f}]\)"
                
                
            row.append(limit_str)

        print(" & ".join(row) + r" \\")
