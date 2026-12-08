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

# old::: pulls_68 = {'clq3': {'comb': {'lin_quad': {'value': 0.0, 'err_low': 0.002862532101567335, 'err_high': 0.002937069101990862}, 'lin': {'value': 0.0, 'err_low': 0.0027642846447214716, 'err_high': 0.003040091939500565}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.00338760163076118, 'err_high': 0.0034286126766878526}, 'lin': {'value': 0.0, 'err_low': 0.0032541104337770045, 'err_high': 0.0035662603519432475}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.004030199772488433, 'err_high': 0.004008620991809632}, 'lin': {'value': 0.0, 'err_low': 0.003848612999403761, 'err_high': 0.004190869423295508}}}, 'cll1': {'comb': {'lin_quad': {'value': -2.1324727981664184e-07, 'err_low': 0.006062043384180727, 'err_high': 0.006178329318177648}, 'lin': {'value': 3.176416021233308e-07, 'err_low': 0.006006229840453406, 'err_high': 0.006236318871538025}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008386258336144644, 'err_high': 0.008589869884987071}, 'lin': {'value': 0.0, 'err_low': 0.008277775423547393, 'err_high': 0.008704288355129486}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.006865856437572613, 'err_high': 0.0070041564335228184}, 'lin': {'value': 0.0, 'err_low': 0.006792495977541311, 'err_high': 0.007080092720346775}}}, 'cHl3': {'comb': {'lin_quad': {'value': 2.167777153090356e-06, 'err_low': 0.006139246712063931, 'err_high': 0.0060153465500642}, 'lin': {'value': -4.51418292186645e-07, 'err_low': 0.006192341057046302, 'err_high': 0.005964650011398601}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008513386904265004, 'err_high': 0.008311865566115522}, 'lin': {'value': 0.0, 'err_low': 0.008629132533962832, 'err_high': 0.00820286976629064}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.006991212830204317, 'err_high': 0.00685189261680078}, 'lin': {'value': 0.0, 'err_low': 0.007066888906205769, 'err_high': 0.0067794273746672445}}}, 'cHq3': {'comb': {'lin_quad': {'value': -2.4510495359209016e-06, 'err_low': 0.0060776729996024235, 'err_high': 0.006202964542430321}, 'lin': {'value': -3.7437279411278726e-06, 'err_low': 0.006017917539929445, 'err_high': 0.006264918420959731}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008378895346049402, 'err_high': 0.008581607359377607}, 'lin': {'value': 0.0, 'err_low': 0.00827088271784137, 'err_high': 0.00869524371918203}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.006905012837660234, 'err_high': 0.007044163195332651}, 'lin': {'value': 0.0, 'err_low': 0.006830893805130995, 'err_high': 0.0071209705572114305}}}}
#pulls_68 = {'clq3': {'comb': {'lin_quad': {'value': 0.0, 'err_low': 0.002862532101567335, 'err_high': 0.002937069101990862}, 'lin': {'value': 0.0, 'err_low': 0.0027642846447214716, 'err_high': 0.003040091939500565}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.0033790237167335042, 'err_high': 0.0034191933608156157}, 'lin': {'value': 0.0, 'err_low': 0.003246264045526823, 'err_high': 0.003556044408781074}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.004030199772488433, 'err_high': 0.004008620991809632}, 'lin': {'value': 0.0, 'err_low': 0.003848612999403761, 'err_high': 0.004190869423295508}}}, 'cll1': {'comb': {'lin_quad': {'value': -2.1324727981664184e-07, 'err_low': 0.006062043384180727, 'err_high': 0.006178329318177648}, 'lin': {'value': 3.176416021233308e-07, 'err_low': 0.006006229840453406, 'err_high': 0.006236318871538025}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008262983381789392, 'err_high': 0.008457235693670212}, 'lin': {'value': 0.0, 'err_low': 0.008156799825528683, 'err_high': 0.008568522195400038}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.006865856437572613, 'err_high': 0.0070041564335228184}, 'lin': {'value': 0.0, 'err_low': 0.006792495977541311, 'err_high': 0.007080092720346775}}}, 'cHl3': {'comb': {'lin_quad': {'value': 2.167777153090356e-06, 'err_low': 0.006139246712063931, 'err_high': 0.0060153465500642}, 'lin': {'value': -4.51418292186645e-07, 'err_low': 0.006192341057046302, 'err_high': 0.005964650011398601}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008357504173475088, 'err_high': 0.008165288958068952}, 'lin': {'value': 0.0, 'err_low': 0.008465112021875842, 'err_high': 0.00806195506378198}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.006991212830204317, 'err_high': 0.00685189261680078}, 'lin': {'value': 0.0, 'err_low': 0.007066888906205769, 'err_high': 0.0067794273746672445}}}, 'cHq3': {'comb': {'lin_quad': {'value': -2.4510495359209016e-06, 'err_low': 0.0060776729996024235, 'err_high': 0.006202964542430321}, 'lin': {'value': -3.7437279411278726e-06, 'err_low': 0.006017917539929445, 'err_high': 0.006264918420959731}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008251031717962648, 'err_high': 0.008445014518011225}, 'lin': {'value': 0.0, 'err_low': 0.008146074362064073, 'err_high': 0.008554955101846678}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.006905012837660234, 'err_high': 0.007044163195332651}, 'lin': {'value': 0.0, 'err_low': 0.006830893805130995, 'err_high': 0.0071209705572114305}}}}
pulls_68 = {'clq3': {'comb': {'lin_quad': {'value': 0.0, 'err_low': 0.00286203824806839, 'err_high': 0.0029378546500869874}, 'lin': {'value': 0.0, 'err_low': 0.002764038891779937, 'err_high': 0.0030406369014384137}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.0033790237167335042, 'err_high': 0.0034191933608156157}, 'lin': {'value': 0.0, 'err_low': 0.003246264045526823, 'err_high': 0.003556044408781074}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.0037945882386784136, 'err_high': 0.0038157297580284962}, 'lin': {'value': 0.0, 'err_low': 0.003644812574481118, 'err_high': 0.003967228286141568}}}, 'cll1': {'comb': {'lin_quad': {'value': 4.6788324311819454e-07, 'err_low': 0.0060597801980185155, 'err_high': 0.006173423059681001}, 'lin': {'value': 1.5845490679566866e-07, 'err_low': 0.006002381112581018, 'err_high': 0.006232985399250336}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008262983381789392, 'err_high': 0.008457235693670212}, 'lin': {'value': 0.0, 'err_low': 0.008156799825528683, 'err_high': 0.008568522195400038}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.00687108526554165, 'err_high': 0.007009925799210987}, 'lin': {'value': 0.0, 'err_low': 0.0067976977744910105, 'err_high': 0.007085989116316744}}}, 'cHl3': {'comb': {'lin_quad': {'value': 1.428019304512418e-06, 'err_low': 0.0061321744589606835, 'err_high': 0.006011203614482448}, 'lin': {'value': -4.550130950065068e-07, 'err_low': 0.006186619675753045, 'err_high': 0.005959173068615931}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008357504173475088, 'err_high': 0.008165288958068952}, 'lin': {'value': 0.0, 'err_low': 0.008465112021875842, 'err_high': 0.00806195506378198}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.007008989043352768, 'err_high': 0.00686955464725327}, 'lin': {'value': 0.0, 'err_low': 0.007085047908340102, 'err_high': 0.006796627494541606}}}, 'cHq3': {'comb': {'lin_quad': {'value': 1.013151404549717e-07, 'err_low': 0.006079158139946493, 'err_high': 0.006194467309680279}, 'lin': {'value': -6.228561494481255e-07, 'err_low': 0.006020577980523914, 'err_high': 0.0062552381986942995}}, 'el': {'lin_quad': {'value': 0.0, 'err_low': 0.008251031717962648, 'err_high': 0.008445014518011225}, 'lin': {'value': 0.0, 'err_low': 0.008146074362064073, 'err_high': 0.008554955101846678}}, 'mu': {'lin_quad': {'value': 0.0, 'err_low': 0.006903687286663205, 'err_high': 0.007043294055048303}, 'lin': {'value': 0.0, 'err_low': 0.006829663429446782, 'err_high': 0.00712008445342242}}}}
#data 
# OLD____pulls_68 = {'clq3': {'comb': {'lin_quad': {'value': -0.0014076213449359942, 'err_low': 0.002741605705233891, 'err_high': 0.002802069719375456}, 'lin': {'value': -0.0013620024365385008, 'err_low': 0.002455577753624896, 'err_high': 0.0027103972988035624}}, 'el': {'lin_quad': {'value': -0.002041911312392397, 'err_low': 0.0031410381367413314, 'err_high': 0.0031366881439168037}, 'lin': {'value': -0.0019759524929175987, 'err_low': 0.0027268972591103736, 'err_high': 0.002962401289453195}}, 'mu': {'lin_quad': {'value': -0.000780432802276465, 'err_low': 0.004061066805615111, 'err_high': 0.004012502280907491}, 'lin': {'value': -0.0007466728124805311, 'err_low': 0.0036942839449001985, 'err_high': 0.004003373198693894}}}, 'cll1': {'comb': {'lin_quad': {'value': 0.0025237976115909076, 'err_low': 0.006167244522664891, 'err_high': 0.006286270201502657}, 'lin': {'value': 0.00254286511409191, 'err_low': 0.006202297502095645, 'err_high': 0.006444052089643897}}, 'el': {'lin_quad': {'value': 0.0005833516271991357, 'err_low': 0.008470986218532876, 'err_high': 0.008681351719030384}, 'lin': {'value': 0.0005845706686272934, 'err_low': 0.00838556517289213, 'err_high': 0.00882021096563837}}, 'mu': {'lin_quad': {'value': 0.001391151326453155, 'err_low': 0.006945561601973967, 'err_high': 0.007086584941136513}, 'lin': {'value': 0.001397159347742445, 'err_low': 0.006929782003331087, 'err_high': 0.007223769954975866}}}, 'cHl3': {'comb': {'lin_quad': {'value': -0.002472462246333862, 'err_low': 0.0062419498803677476, 'err_high': 0.006121997954616312}, 'lin': {'value': -0.0024909573092656958, 'err_low': 0.006395830343997128, 'err_high': 0.006155932267079015}}, 'el': {'lin_quad': {'value': -0.0007936086678307675, 'err_low': 0.00858901096721966, 'err_high': 0.008394418195276282}, 'lin': {'value': -0.0007942263545157857, 'err_low': 0.008755789169112444, 'err_high': 0.008327492708048157}}, 'mu': {'lin_quad': {'value': -0.0013896750841161066, 'err_low': 0.007073147428071206, 'err_high': 0.006931655123718338}, 'lin': {'value': -0.0013955323092091022, 'err_low': 0.007210140302736463, 'err_high': 0.006915730285845943}}}, 'cHq3': {'comb': {'lin_quad': {'value': 0.002557603362279224, 'err_low': 0.00618625214723646, 'err_high': 0.006310018088723254}, 'lin': {'value': 0.0025782357653804412, 'err_low': 0.006224531954145755, 'err_high': 0.006467895876046828}}, 'el': {'lin_quad': {'value': 0.0006650087141156292, 'err_low': 0.008464413209358724, 'err_high': 0.008673010619166522}, 'lin': {'value': 0.0006665985162612742, 'err_low': 0.008385861889640507, 'err_high': 0.008818155439905813}}, 'mu': {'lin_quad': {'value': 0.001409822514701773, 'err_low': 0.0069867267563786875, 'err_high': 0.007128098140268122}, 'lin': {'value': 0.0014158424269282933, 'err_low': 0.006970909962549352, 'err_high': 0.007267625440656698}}}}

if "data" in plotter.results_folder:
    #pulls_68 = {'clq3': {'comb': {'lin_quad': {'value': -0.0014076213449359942, 'err_low': 0.002741605705233891, 'err_high': 0.002802069719375456}, 'lin': {'value': -0.0013620024365385008, 'err_low': 0.002455577753624896, 'err_high': 0.0027103972988035624}}, 'el': {'lin_quad': {'value': -0.002070909775013563, 'err_low': 0.0031369265873314282, 'err_high': 0.0031381499496382953}, 'lin': {'value': -0.0020034560897762566, 'err_low': 0.002704804960286328, 'err_high': 0.002968733543907876}}, 'mu': {'lin_quad': {'value': -0.000780432802276465, 'err_low': 0.004061066805615111, 'err_high': 0.004012502280907491}, 'lin': {'value': -0.0007466728124805311, 'err_low': 0.0036942839449001985, 'err_high': 0.004003373198693894}}}, 'cll1': {'comb': {'lin_quad': {'value': 0.0025237976115909076, 'err_low': 0.006167244522664891, 'err_high': 0.006286270201502657}, 'lin': {'value': 0.00254286511409191, 'err_low': 0.006202297502095645, 'err_high': 0.006444052089643897}}, 'el': {'lin_quad': {'value': 0.0017100580914245712, 'err_low': 0.00839850007773047, 'err_high': 0.008597218934250054}, 'lin': {'value': 0.0017178153449037836, 'err_low': 0.008373422121061494, 'err_high': 0.008798828720008745}}, 'mu': {'lin_quad': {'value': 0.001391151326453155, 'err_low': 0.006945561601973967, 'err_high': 0.007086584941136513}, 'lin': {'value': 0.001397159347742445, 'err_low': 0.006929782003331087, 'err_high': 0.007223769954975866}}}, 'cHl3': {'comb': {'lin_quad': {'value': -0.002472462246333862, 'err_low': 0.0062419498803677476, 'err_high': 0.006121997954616312}, 'lin': {'value': -0.0024909573092656958, 'err_low': 0.006395830343997128, 'err_high': 0.006155932267079015}}, 'el': {'lin_quad': {'value': -0.0017770402419262155, 'err_low': 0.008488906485302589, 'err_high': 0.008292906620537999}, 'lin': {'value': -0.0017903402462877693, 'err_low': 0.008691026489945916, 'err_high': 0.0082839566428693}}, 'mu': {'lin_quad': {'value': -0.0013896750841161066, 'err_low': 0.007073147428071206, 'err_high': 0.006931655123718338}, 'lin': {'value': -0.0013955323092091022, 'err_low': 0.007210140302736463, 'err_high': 0.006915730285845943}}}, 'cHq3': {'comb': {'lin_quad': {'value': 0.002557603362279224, 'err_low': 0.00618625214723646, 'err_high': 0.006310018088723254}, 'lin': {'value': 0.0025782357653804412, 'err_low': 0.006224531954145755, 'err_high': 0.006467895876046828}}, 'el': {'lin_quad': {'value': 0.0017406970372064734, 'err_low': 0.00838818979177228, 'err_high': 0.008585830518758405}, 'lin': {'value': 0.0017484431966431659, 'err_low': 0.00836457608700531, 'err_high': 0.008786964398194656}}, 'mu': {'lin_quad': {'value': 0.001409822514701773, 'err_low': 0.0069867267563786875, 'err_high': 0.007128098140268122}, 'lin': {'value': 0.0014158424269282933, 'err_low': 0.006970909962549352, 'err_high': 0.007267625440656698}}}}
    pulls_68 = {'clq3': {'comb': {'lin_quad': {'value': -0.0013430279463434447, 'err_low': 0.0027421893561194633, 'err_high': 0.0028057166373340954}, 'lin': {'value': -0.0013045117668777362, 'err_low': 0.0024685372092210045, 'err_high': 0.002725298242942238}}, 'el': {'lin_quad': {'value': -0.002070909775013563, 'err_low': 0.0031369265873314282, 'err_high': 0.0031381499496382953}, 'lin': {'value': -0.0020034560897762566, 'err_low': 0.002704804960286328, 'err_high': 0.002968733543907876}}, 'mu': {'lin_quad': {'value': -0.0008711585456128157, 'err_low': 0.0038089800480714474, 'err_high': 0.0038068632206887114}, 'lin': {'value': -0.0008361399402629921, 'err_low': 0.0034836846475919665, 'err_high': 0.0037796226295650037}}}, 'cll1': {'comb': {'lin_quad': {'value': 0.0023732236083367298, 'err_low': 0.006158761344295003, 'err_high': 0.006276593448540213}, 'lin': {'value': 0.002389453320807888, 'err_low': 0.00618704947916975, 'err_high': 0.00642949262721114}}, 'el': {'lin_quad': {'value': 0.0017100580914245712, 'err_low': 0.00839850007773047, 'err_high': 0.008597218934250054}, 'lin': {'value': 0.0017178153449037836, 'err_low': 0.008373422121061494, 'err_high': 0.008798828720008745}}, 'mu': {'lin_quad': {'value': 0.001461318025106948, 'err_low': 0.006958578858323234, 'err_high': 0.007100276901594291}, 'lin': {'value': 0.0014678770909813466, 'err_low': 0.006945479743090058, 'err_high': 0.007241006967603863}}}, 'cHl3': {'comb': {'lin_quad': {'value': -0.002368677861292099, 'err_low': 0.006231568111513722, 'err_high': 0.006113219144582123}, 'lin': {'value': -0.0023848992215778253, 'err_low': 0.006382673206238857, 'err_high': 0.0061418660369110005}}, 'el': {'lin_quad': {'value': -0.0017770402419262155, 'err_low': 0.008488906485302589, 'err_high': 0.008292906620537999}, 'lin': {'value': -0.0017903402462877693, 'err_low': 0.008691026489945916, 'err_high': 0.0082839566428693}}, 'mu': {'lin_quad': {'value': -0.0014462126931891817, 'err_low': 0.007097914046943958, 'err_high': 0.006956008817129262}, 'lin': {'value': -0.001452526289300522, 'err_low': 0.007238149072085978, 'err_high': 0.00694209193223072}}}, 'cHq3': {'comb': {'lin_quad': {'value': 0.0023725603181912903, 'err_low': 0.006178897714435658, 'err_high': 0.006297593448949188}, 'lin': {'value': 0.002389261174478179, 'err_low': 0.006208001145982154, 'err_high': 0.006450242629356509}}, 'el': {'lin_quad': {'value': 0.0017406970372064734, 'err_low': 0.00838818979177228, 'err_high': 0.008585830518758405}, 'lin': {'value': 0.0017484431966431659, 'err_low': 0.00836457608700531, 'err_high': 0.008786964398194656}}, 'mu': {'lin_quad': {'value': 0.0014855101953230587, 'err_low': 0.006993061676397267, 'err_high': 0.007135595318868312}, 'lin': {'value': 0.0014922832111460595, 'err_low': 0.0069805442791035874, 'err_high': 0.007278455815902252}}}}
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
mg.GetXaxis().SetTitle ( r"c_{i} / \Lambda^{2} [TeV^{-2}]")
mg.GetXaxis().SetTitleOffset(1)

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
                print (category, pull_type, coeff, ": ", f"[{x_val+x_err_high:.4f} , ", f"{x_val-x_err_low:.4f}]")
            else:
                print (category, pull_type, coeff, ": ", f"[+{x_val*100+x_err_high*100:.2f} ,",f"{x_val*100-x_err_low*100:.2f}]")
                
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

linesvert = []

for i, coeff in enumerate(wilson_coefficients):
    y_base = n_coeffs - i 
    for category in ["el", "mu", "comb"]:
        for pull_type in ["lin", "lin_quad"]:
            pull = pulls_68[coeff][category][pull_type]
            x_val = pull["value"]
            x_err_low = pull["err_low"]
            x_err_high = pull["err_high"]
            
            if coeff == "clq3":
                print (category, pull_type, coeff, ": ", f"[{x_val+x_err_high:.4f} , ", f"{x_val-x_err_low:.4f}]")
            else:
                print (category, pull_type, coeff, ": ", f"[+{x_val*100+x_err_high*100:.2f} ,",f"{x_val*100-x_err_low*100:.2f}]")
                
            y_val = y_base + offsets[pull_type][category]

             # Define vertical tick size
            tick_size = 0.05  # Adjust for longer/shorter ticks
            
            # Create vertical tick marks
            line_low = ROOT.TLine(x_val - x_err_low, y_val - tick_size, x_val - x_err_low, y_val + tick_size)
            line_high = ROOT.TLine(x_val + x_err_high, y_val - tick_size, x_val + x_err_high, y_val + tick_size)

            # Set line properties
            for line in [line_low, line_high]:
                line.SetLineColor(colors[category])
                line.SetLineStyle(1)  # Change color if needed
                line.SetLineWidth(3)  # Make it visible

            # Store and draw the lines
            linesvert.append(line_low)
            linesvert.append(line_high)

# Draw the stored lines
for line in linesvert:
    line.Draw()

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
plotter.ATLASLabel(0.21,0.95,"", ROOT.kBlack, 0.034)
#myText(0.49, 0.97, 1, 0.042, channel)
text = "Expected 95% CL limits"
if "data" in plotter.results_folder:
    text = "Observed 95% CL limits"

text2 = "#sqrt{s} = 13 TeV, 140 fb^{-1}"
    
plotter.myText(0.54, 0.91, 1, 0.034, text)
plotter.myText(0.21, 0.91, 1, 0.034, text2)

canvas.Update()
name = "wilson_pulls_each_"+plotter.results_folder
if doAll:
    name = "wilson_pulls_each_"+plotter.results_folder
canvas.SaveAs(plotter.outdir+name+".pdf")
