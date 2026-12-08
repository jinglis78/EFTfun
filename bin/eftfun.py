#!/usr/bin/env python
import sys
sys.path.insert(0, '../python')
sys.path.insert(0, 'python')
import MyConfigParser
from ROOT import TFile,RooWorkspace,gROOT,TCanvas,RooFit,RooMsgService
from optparse import OptionParser
import re,os,time,math
from subprocess import call
from glob import glob
import logging
import yaml
gROOT.SetBatch(True)

def main():    
    parser = OptionParser()
    parser.add_option("-i", "--config", dest="config",
                      help="Read input config FILE. Mandatory.", metavar="FILE")
    parser.add_option("-o", "--outname", dest="outname",default=None,
                      help="Write output to OUTNAME.root and in folder OUTNAME/", metavar="OUTNAME")
    parser.add_option("-m", "--method",
                      dest="method",default="fit",
                      help="Method to be run, can be one of fit,scan,profilelikelihood,workspace,histo,parallel,collect: fit - perform a maximum likelihood fit with MIGRAD+HESSE, scan - perform a profile likelihood scan of one or multiple POIs, pulls - calculate nuisance parameter pulls and best fit values and errors with MINOS, profilelikelihood - run the RooStats ProfileLikelihoodCalculator to calculate confidece intervals, pca - run principal component analysis for linear fit, workspace - write out workspace and ModelConfig, histo - just write out histograms with given parameter values e.g. for validation of the parametrisation, parallel - prepare parallelized scan, collect - collect and plot results from a parallelized scan"
    )
    parser.add_option("-p", "--poi",dest='poi',default=None,
                      help="Parameters of interest, comma separated. In the case of a maximum likelihood fit, POIs will always be floating.")
    parser.add_option("-q", "--quiet",
                      action="store_true", dest="quiet", default=False,
                      help="Print less.")
    parser.add_option("-r", "--scanrange",
                      dest="scanrange",default='3',metavar='SCANRANGE',
                      help="Scan range, either given as min:max or one number. If only one number, scan will be performed in range (-SCANRANGE*error+central,central+SCANRANGE*error). For multiple POIs, multiple scan ranges can be given, separated by commas. Only relevant for method 'scan'.")
    parser.add_option("-c", "--constant", dest="constant", metavar="CONSTANTPARS",
                      help="Parameters that are set constant ('all' for all coefficients except nuisance parameters). Can be both nuisance parameters and POIs. Comma separated.")
    parser.add_option("-s", "--set_initial", dest="set_initial", metavar="PARAMETERSETTING",
                      help="Set parameters to specific (initial) values with par1=x,par2=y,... Can be both nuisance parameters and POIs.")
    parser.add_option("-d", "--deactivate_uncertainties",metavar='PATTERN',
                      dest="deactivate_uncertainties", default=None,
                      help="Deactivate systematics (i.e. set them constant) that match the pattern given.")
    parser.add_option("-n", "--nsteps",dest="nsteps",default='200',
                      help="Number of steps in scan (only relevant for method 'scan' or 'toys').")
    parser.add_option("-t", "--ntoys",dest="ntoys",default=-1,
                      help="Number of toys (calculate test profile likelihood statistic distribution with toys instead of assuming Wilks').")
    parser.add_option("-a", "--asimov",
                      action="store_true", dest="asimov", default=False,
                      help="Run on asimov dataset (i.e. exchange data with sm prediction)?")
    parser.add_option("-l", "--linear",
                      action="store_true", dest="linear", default=False,
                      help="Consider only effects linear in EFT coefficients?")
    parser.add_option("--quad",
                      action="store_true", dest="quad", default=False,
                      help="Consider only effects quadratic in EFT coefficients?")
    parser.add_option("-w", "--write_more",
                      action="store_true", dest="write_more", default=False,
                      help="Save all floating parameter values during scan in TTree? Will also plot non-linear parameter correlations.")
    parser.add_option("-f", "--force",
                      action="store_true", dest="force", default=False,
                      help="Run without user interaction?")
    parser.add_option("--override",
                      dest="override", default=None,
                      help="Override option in config. Syntax: Configname1:Section1.Option1=Value1,Configname2:Section2.Option2=Value2,... . Configname can also be 'measurements' or 'main' as shortcut for all measurments or the main cfg.")
    parser.add_option("--measurements",
                      dest="measurements", default='all',
                      help="Comma separated list of measurements to be included (default: include all measurements)")
    parser.add_option("--repara",
                      action="store_true", dest="repara", default=False,
                      help="Use reparametrization given in config?")
    parser.add_option("-g", "--groups",dest="groups",default=None,
                      help="Parameter groups for PCA, e.g. c1,c2:c2,c3,c4:c5.")
    parser.add_option("--robust",
                      dest="robust", default=1,
                      help="Robustness. Best to be kept at 1 or 2. Should the fit be complicated or fail too often use 3. 0 for faster fits.")
    parser.add_option("--offset",
                      action="store_true", dest="offset", default=False,
                      help="Don't subtract min NLL")
    parser.add_option("--implicitscan",
                      dest="implicitscan", default=None,
                      help="Profile variable manually in case it is too complicated for minuit (e.g. due to local minima), syntax: paramter:steps:min:max")
    parser.add_option("--conts1d",
                      action="store_true", dest="conts1d", default=False,
                      help="Use contours corresponding to 1D chi2 also 2D fits")
    parser.add_option("--conts2d",
                      action="store_true", dest="conts2d", default=False,
                      help="Use contours corresponding to 2D chi2 also for 1D fits")
    parser.add_option("--njobs",
                      dest="njobs", default=1,
                      help="Number of jobs/cores for parallel scan")
    parser.add_option("--cluster",
                      dest="cluster", default=None,
                      help="Cluster type to run on (needs to be implemented in Multicore.py). Use single/multicore if None.")
    parser.add_option("--first",
                      dest="first", default=-1,
                      help="First point of parallized scan")
    parser.add_option("--last",
                      dest="last", default=-1,
                      help="Last point of parallized scan")
    parser.add_option("--parallel_job",
                      action="store_true", dest="parallel_job", default=False,
                      help="This is a parallel job (internal use only)")
    parser.add_option("--doBigFit",
                      action="store_true", dest="doBigFit", default=False,
                      help="This is if you want to produce cross-section vs c_i plots for each bin")
    parser.add_option("--do95",
                      action="store_true", dest="do95", default=False,
                      help="This is if you want to produce pull plots at 95% CL")



    options,args=parser.parse_args()

    if  options.method==None:
        parser.print_help()
        logging.warning('need method')
    elif  options.config==None:
        parser.print_help()
        logging.warning('need config or input files')
    elif  options.outname==None:
        parser.print_help()
        logging.warning('need outname')
    elif (options.method=='scan' or options.method=='profilelikelihood' or options.method=='impacts' ) and options.poi==None:
        parser.print_help()
        logging.warning('need poi')
    else:
        fit(options,options.config,options.outname,options.method,options.poi,options.scanrange,options.nsteps,options.ntoys,options.asimov,options.linear,options.quad,options.deactivate_uncertainties,options.constant,options.set_initial,options.quiet,options.write_more,options.force,options.override,options.measurements,options.repara,options.groups,options.robust,options.offset,options.implicitscan,options.conts1d,options.conts2d,options.njobs,options.cluster,options.first,options.last,options.parallel_job,options.doBigFit,options.do95)


def fit(options,config,outname,method,poi,scanrange,nsteps,ntoys,asimov,linear,quad,deactivate_uncertainties,constant,set_initial,quiet,write_more,force,override,measurements_included,repara,groups,robust,offset,implicitscan,conts1d,conts2d,njobs,cluster,first,last,parallel_job,doBigFit,do95s):

    if not '/' in outname:
        outname='results/'+outname
    if not os.path.exists(outname):
        os.makedirs(outname)

    logging.basicConfig(format='%(levelname)s:%(message)s',level=logging.INFO,filename=outname+'/log')
    if quiet:
        RooMsgService.instance().setGlobalKillBelow(RooFit.FATAL)
    else:
        logging.getLogger().addHandler(logging.StreamHandler(sys.stdout))
        
    if os.path.exists(outname+'.root'): # and (force or Utils.ask("Outfile {0}.root already exists, update (u) or recreate (r)? You can also ctrl+c and set a different name with the -o flag.".format(outname),['u'],['r'])):        
        f=TFile(outname+'.root','UPDATE')
        logging.warning('updating '+outname+'.root')
    else:
        f=TFile(outname+'.root','RECREATE')

    #importing here so logging is set up...
    import Utils,Plotting,Multicore
    from Measurement import Measurement
    from Theory import Theory
    from Prediction import Prediction
    from Combination import Combination
    
    logging.info('--------------------------------------')
    logging.info('running fit with following parameters:')
    logging.info('config '+str(config))
    logging.info('outname '+str(outname))
    logging.info('poi '+str(poi))
    logging.info('scanrange '+str(scanrange))
    logging.info('nsteps '+str(nsteps))
    logging.info('ntoys '+str(ntoys))
    logging.info('asimov '+str(asimov))
    logging.info('linear '+str(linear))
    logging.info('quad '+str(quad))
    logging.info('deactivate_uncertainties '+str(deactivate_uncertainties))
    logging.info('constant '+str(constant))
    logging.info('set_initial '+str(set_initial))
    logging.info('quiet '+str(quiet))
    logging.info('write_more '+str(write_more))
    logging.info('override '+str(override))
    logging.info('measurements '+str(measurements_included))
    logging.info('repara '+str(repara))
    logging.info('groups '+str(groups))
    logging.info('robust '+str(robust))
    logging.info('offset '+str(offset))
    logging.info('implicitscan '+str(implicitscan))
    logging.info('conts1d '+str(conts1d))
    logging.info('conts2d '+str(conts2d))
    logging.info('njobs '+str(njobs))
    logging.info('cluster '+str(cluster))
    logging.info('first '+str(first))
    logging.info('last '+str(last))
    logging.info('parallel_job '+str(parallel_job))
    logging.info('--------------------------------------')

    if quiet:
        pass
        
    if poi==None:
        pois=[]
    else:
        pois=poi.split(',')

    nsteps=[int(n) for n in nsteps.split(',')]

    njobs=int(njobs)
    parallel=(not cluster is None or njobs>1)
    if parallel and not (method=='scan' or method=='parallel'):
        logging.warning('parallel running only supported for "scan" method, reset to single core')
        parallel=False
        njobs=1
        cluster=None
        

    if method=='parallel' or parallel:
        if config is None or len(pois)==0 or int(njobs)<=1 or outname is None:
            raise Exception('Need input config, pois (-p), njobs>1, and outname (-o)!')
        jobs=Multicore.prepareScripts(outname,options,pois,njobs,nsteps)
        parallel_jobs=[]
        if method=='parallel':
            logging.info('Now run the following scripts')
        for j in jobs:
            if method=='parallel':
                logging.info(j+'.sh')
            else:
                parallel_jobs.append(j+'.sh')
        if method=='parallel':
            logging.info('Then plot results with')
            logging.info('source'+outname+'/plot.sh')
        logging.info('Will setup model for testing only...')
        logging.info('------------------------------------------------')
        
    if not method=='collect':
        main_cfg_name=config
        main_cfg = MyConfigParser.MyConfigParser()
        main_cfg.optionxform = str

        if override!=None:
            overrides=override.split(',')
        else:
            overrides=[]
        overrides_main=[]
        for ovr in overrides:
            if ovr.split(':')[0]=='main' or ovr.split(':')[0]==main_cfg_name:
                overrides_main+=[':'.join(ovr.split(':')[1:])]
        
        main_cfg_name=MyConfigParser.expandCfg(main_cfg_name,overrides_main,parallel_job)
        main_cfg.read(main_cfg_name)

        theory=Theory()
        if main_cfg.has_section('Ranges'):
            ranges = dict(x for x in main_cfg.itemsAndRm('Ranges'))
        else:
            ranges = {}
        default_range=None
        if main_cfg.has_option('General','default_range'):
            default_range=main_cfg.getAndRm('General','default_range')
        if main_cfg.has_option('General','coeffs'):
            for c in main_cfg.getAndRm('General','coeffs').split():
                if c in ranges:
                    rng=[float(x) for x in ranges[c].split()]
                elif default_range!=None:
                    rng=[float(x) for x in default_range.split()]
                else:
                    raise Exception("No range given for coefficient "+c+" and no default range set")
                assert len(rng)==2
                theory.addCoeff(c,rng)
        correlated_measurements=[]
        if main_cfg.has_option('General','correlated_measurements'):
            correlated_measurements=main_cfg.getAndRm('General','correlated_measurements').split()
        c_mapping={}
        cs_new=[]
        if main_cfg.has_section('Reparameterization'):
            for cnew,para in main_cfg.itemsAndRm('Reparameterization'):
                cs_new.append(cnew)
                c_mapping[cnew]={}
                for cold,x in zip(theory.getCoeffNames(),[float(x) for x in para.split()]):
                    c_mapping[cnew][cold]=x
        measurements=[]
        predictions=[]
        for cfg_name in main_cfg.getAndRm('General','measurement_configs').split():
            cfg=MyConfigParser.MyConfigParser()
            cfg.optionxform = str
            if not os.path.exists(cfg_name):
                cfg_name_orig=cfg_name
                cfg_name='/'.join(main_cfg_name.split('/')[:-1])+'/'+cfg_name
            if not os.path.exists(cfg_name):
                raise Exception("Could not find path "+cfg_name_orig+" or "+cfg_name)
            overrides_measurement=[]
            for ovr in overrides:
                if ovr.split(':')[0]=='measurements' or ovr.split(':')[0]==cfg_name:
                    overrides_measurement+=[':'.join(ovr.split(':')[1:])]
            cfg.read(MyConfigParser.expandCfg(cfg_name,overrides_measurement,parallel_job))
#            if method=='parallel' or parallel:
#                continue
            measurement_name=cfg.getAndRm('Measurement','name')
            if not measurements_included=='all' and not measurement_name in [x.strip() for x in measurements_included.split(',')]:
                continue
            reco_level=False
            if cfg.has_option('Measurement','reco_level'):
                reco_level=cfg.getbooleanAndRm('Measurement','reco_level')
            per_bin_width=False
            if cfg.has_option('Measurement','per_bin_width'):
                per_bin_width=cfg.getbooleanAndRm('Measurement','per_bin_width')
            binning=None
            if cfg.has_option('Measurement','binning'):
                binning=[float(x) for x in cfg.getAndRm('Measurement','binning').split()]
            binlabels=None
            if cfg.has_option('Measurement','binlabels'):
                binlabels=cfg.getAndRm('Measurement','binlabels').split()
            blind=None
            if cfg.has_option('Measurement','blind'):
                blind=[int(x) for x in cfg.getAndRm('Measurement','blind').split()]
            logging.info("creating prediction for "+measurement_name)
            prediction=Prediction(measurement_name,theory,per_bin_width=per_bin_width,binning=binning,blind=blind,binlabels=binlabels)
            assert prediction.name not in [p.name for p in predictions]

            prediction.setSMfromCfg(cfg.getAndRm('Measurement','sm'))
            if cfg.has_option('Measurement','renorm_sm'):        
                prediction.setNormHistoFromCfg(cfg.getAndRm('Measurement','renorm_sm'))
            if cfg.has_option('Measurement','scaling_factor'):
                prediction.setScalingFromCfg(cfg.getAndRm('Measurement','scaling_factor'))
            if cfg.has_option('Measurement','stat_unc_threshold'):
                prediction.stat_unc_threshold=float(cfg.getAndRm('Measurement','stat_unc_threshold'))
            rebin=None
            if cfg.has_option('Measurement','rebin'):
                rebin=cfg.getAndRm('Measurement','rebin')

            #linear_corrections={}
            #if cfg.has_section('Linear Corrections'):
            #    for name,effect in cfg.itemsAndRm('Linear Corrections'):
            #        if name not in theory.getCoeffNames():
            #            continue
            #        else:                    
            #            linear_corrections[name]=float(effect)

            if cfg.has_section('Linear Effects'):
                if quad or method=='muworkspace':
                    cfg.remove_section('Linear Effects')
                else:
                    for name,effect in cfg.itemsAndRm('Linear Effects'):
                        if name not in theory.getCoeffNames():
                            continue
                        if not prediction.setEffectFromCfg(1,name,effect):
                            logging.warning("Could not find linear effect for "+name+" and measurement "+measurement_name+" -- assuming it is zero")

            if cfg.has_section('Linear Corrections'):
                if quad or method=='muworkspace':
                    cfg.remove_section('Linear Corrections')
                else:
                    for name,effect in cfg.itemsAndRm('Linear Corrections'):
                        if name not in theory.getCoeffNames():
                            continue
                        if not prediction.setEffectFromCfg(1,name,effect,add=True):
                            logging.warning("Could not find linear correction for "+name+" and measurement "+measurement_name+" -- assuming it is zero")

            if cfg.has_section('Quadratic Effects'):
                if linear or method=='muworkspace':
                    cfg.remove_section('Quadratic Effects')
                else:
                    names_set=[]
                    for name,effect in cfg.items('Quadratic Effects'):
                        if not len(name.split())==2:
                            raise Exception('Quadratic effects need to be denoted with two coefficients (e.g. c1 c1 or c1 c2)and not like this: '+name)
                        if name.split()[0] not in theory.getCoeffNames() or  name.split()[1] not in theory.getCoeffNames():
                            continue                    
                        if prediction.setEffectFromCfg(2,name,effect):
                            names_set+=[' '.join(name.split())]
                    for name,effect in cfg.itemsAndRm('Quadratic Effects'):
                        if name.split()[0] not in theory.getCoeffNames() or  name.split()[1] not in theory.getCoeffNames():
                            continue
                        reverse=name.split()[1]+' '+name.split()[0]
                        if not name in names_set and not reverse in names_set:
                            logging.warning("Could not find quadratic effect for "+name+" or "+reverse+" and measurement "+measurement_name+" -- assuming it is zero")
            if cfg.has_section('Prediction Uncertainties'):
                for theo_syst_name,theo_syst in cfg.itemsAndRm('Prediction Uncertainties'):
                    prediction.addUncertaintyFromCfg(theo_syst_name,theo_syst,reco_level=reco_level)

            if cfg.has_section('Backgrounds'):
                for name,data in cfg.itemsAndRm('Backgrounds'):
                    assert reco_level
                    prediction.addBackgroundFromCfg(name,data)
                if cfg.has_section('Background Uncertainties'):
                    for bkg_syst_name,bkg_syst in cfg.itemsAndRm('Background Uncertainties'):
                        assert reco_level
                        prediction.addBkgUncertaintyFromCfg(bkg_syst_name,bkg_syst)

            logging.info("creating measurement for "+measurement_name)
            measurement=Measurement(measurement_name,per_bin_width=per_bin_width,binning=binning,reco_level=reco_level,theory=theory,blind=blind,binlabels=binlabels)
            assert not measurement.name in [m.name for m in measurements]
            if asimov:
                measurement.setMeasuredFromCfg(cfg.getAndRm('Measurement','measured'))
                asmimov_data=prediction.getNominal()
                for b in list(prediction.backgrounds.values()):
                    asmimov_data=[x+y for x,y in zip(asmimov_data,b.getNominal())]
                measurement.setMeasured(asmimov_data)

            else:
                measurement.setMeasuredFromCfg(cfg.getAndRm('Measurement','measured'))
            if cfg.has_option('Measurement','covariance'):
                measurement.setCovFromCfg(cfg.getAndRm('Measurement','covariance'))
            elif cfg.has_option('Measurement','correlation') and cfg.has_option('Measurement','correlated_uncertainty'):
                measurement.setErrAndCorrFromCfg(cfg.getAndRm('Measurement','correlated_uncertainty'),cfg.getAndRm('Measurement','correlation'))
            elif not measurement.reco_level:
                logging.warning('neither covariance nor correlation+uncertainty in config, covariance will be built from sources only, will likely mean uncorrelated statistical uncertainties')
            if cfg.has_section('Measurement Uncertainties'):
                logging.info("adding uncertainties for "+measurement_name)
                for exp_syst_name,exp_syst in cfg.itemsAndRm('Measurement Uncertainties'):
                    measurement.addUncertaintyFromCfg(exp_syst_name,exp_syst)

            for s in cfg.sections():
                if len(cfg.options(s))>0:
                    raise Exception('Unused option '+','.join(cfg.options(s))+' in section '+s)

            if not rebin is None:
                if len(rebin.split())==1:
                    combinebins=int(rebin)
                else:
                    combinebins=[int(x) for x in rebin.split()]
                measurement.rebin(combinebins)
                prediction.rebin(combinebins)

            if method=='pca' or method=='muworkspace' or method=='scalepca' or method=='pdfpca':
                logging.info('Modify model: add extra scaling factors')
                scaling=[]
                for i in range(prediction.nbins):
                    s='mu_{}_{}'.format(prediction.name,i)
                    scaling.append(s)
                    theory.addCoeff(s,(-100,100))
                print ("Setting the scaling for ", scaling, " (AKA adding scaling parameters to scaling_pars)")
                prediction.setScaling(scaling,scaling)
                print ("scaling_pars: ", prediction.scaling_pars)


            measurements+=[measurement]
            predictions+=[prediction]

        if repara and c_mapping!=None:
            theory.rePara(cs_new,c_mapping)
            for p in predictions:
                p.rePara(cs_new,c_mapping)
        logging.info('Ingredients ------------------------------------------------')
        for measurement,prediction in zip(measurements,predictions):
            logging.info('Measurement: '+measurement.name)
            logging.info('')
            logging.info('Measured: '+' '.join([str(x.getVal()) for x in measurement.central_values]))
            logging.info('')
            if measurement.binlabels and isinstance(measurement.binlabels[0],str):
                logging.info("Labels: "+' '.join(measurement.binlabels))
                logging.info('')
            if measurement.getMeasurementCorrectionString()!=None:
                logging.info('Measurement correction formulas:')
                for i,s in enumerate(measurement.getMeasurementCorrectionString()):
                    logging.info('')
                    logging.info('bin {}:'.format(i))
                    logging.info(s.replace(')+',')\n+').replace('))','))\n'))
            if not measurement.reco_level:
                logging.info('Uncertainty (excluding nuisance parameters): '+' '.join(["{:.2f}% ".format(100.*x) for x in measurement.getRelErr()]))
                logging.info('')
                logging.info('Correlation matrix:')
                corr_mat=measurement.getCorr()
                for i in range(measurement.nbins):
                    logging.info(' '.join(["{:.2f}".format(round(x,2)) for x in [corr_mat[i][j] for j in range(measurement.nbins)]]))
                    
                logging.info('')
                logging.info('Covariance matrix:')
                cov_mat=measurement.getCovarianceMatrix()
                for i in range(measurement.nbins):
                    logging.info(' '.join(["{:.16f}".format(round(x, 16)) for x in [cov_mat[i][j] for j in range(measurement.nbins)]]))


            logging.info('Prediction formulas:')
            for i,s in enumerate(prediction.getPredictionStrings()):
                logging.info('')
                logging.info('bin {}:'.format(i))
                logging.info(s.replace(')+',')\n+').replace('))','))\n'))
            logging.info('')
            logging.info('------------------------------------------------')
        if method=='parallel':
            return
        main_name=main_cfg.getAndRm('General','name')        

        combination=Combination(theory,predictions,measurements,main_name,correlated_measurements=correlated_measurements,verbose=(not quiet),robust=robust) 
        theory.setConstantFromCfg(constant,pois)
        theory.deactivateUncertainties(deactivate_uncertainties)
        if set_initial!=None:
            for x in set_initial.split(','):
                par=x.split("=")[0].strip()
                val=float(x.split("=")[1].strip())
                theory.setInitialVal(par,val)

        for s in main_cfg.sections():
            if len(main_cfg.options(s))>0:
                raise Exception('Unused option '+','.join(main_cfg.options(s))+' in section '+s)


        #if not force and not quiet:
        #    input('Does the above look right (check before we are getting spammed by RooFit and Minuit)? Press Enter to continue.')

    start_time = time.time()

    collect=(method=='collect' or parallel)
                   
    if method=='workspace' or method=='muworkspace':
        if len(pois)==0:
            pois='all'
        f.cd()
        w=combination.createWorkspace(pois)
        w.Write()
    elif method=='printpara':
        res={}
        for p in predictions:
            res.update(p.printPara())
        with open(outname+'.yml','w') as fyml:
            yaml.dump(res,fyml)
    elif method=='histo':
        for p in predictions:
            p.plotPrefit(f)
            p.plotPrefit(f,statonly=True)
            p.plotScaling2D(f)
        for m in measurements:
            m.plotPrefit(f)

    elif method=='scan' or collect:
        if method=='collect':
            if len(pois)<1 or outname is None:
                raise Exception("Need to specify POIs and output location for result collection")
        extra_outfile=None
        if write_more:
            extra_outfile=f
            if collect:
                logging.warning('Cannot (yet) collect extra info')
                extra_outfile=None
        #TODO: remove old function
        if not collect and len(pois)==1 and int(ntoys)<=0 and int(first)<0 and int(last)<0:
            poi=pois[0]
            if ':' in str(scanrange):
                actual_scanrange=[float(x) for x in scanrange.split(':')]
            else:        
                actual_scanrange=float(scanrange)
            if implicitscan is None:
                prof=combination.profile1D(poi,actual_scanrange,nsteps[0],extra_outfile=extra_outfile,inclOffset=offset)
            else:
                profs=[]
                impl_par,impl_n,impl_min,impl_max=implicitscan.split(':')
                logging.info(' '.join(['repeating scan with',impl_par,'set from',impl_min,'to',impl_max,'in',impl_n,'steps']))
                for impl_x in [float(impl_min)+float(x)*(float(impl_max)-float(impl_min))/(int(impl_n)-1) for x in range(int(impl_n))]:
                    theory.setConstant(impl_par,impl_x)
                    theory.setInitialVal(impl_par,impl_x)
                    profs.append(combination.profile1D(poi,actual_scanrange,nsteps[0],extra_outfile=extra_outfile,inclOffset=True))
                prof=[]
                total_min=1e9
                for pointresults in map(list, list(zip(*profs))):
                    best=1e9
                    for x in pointresults:
                        best=min(x[1],best)
                    total_min=min(best,total_min)
                    prof.append((pointresults[0][0],best))
                prof=[(x[0],x[1]-total_min) for x in prof]
            Plotting.graphProfile1D('g_scan_'+poi,prof,f)
            Plotting.canvasProfile1D('c_scan_'+poi,prof,f,poi,outfolder=outname,conts2d=conts2d)
            if write_more:
                for par in combination.all_results:
                    if par==poi:
                        continue
                    prof2=[(prof[i][0],y) for i,y in enumerate(combination.all_results[par])]
                    Plotting.graphProfile1D('g_scan_'+'_'.join([poi,par]),prof2,f,isNLL=False)
                    Plotting.canvasProfile1D('c_scan_'+'_'.join([poi,par]),prof2,f,poi,par,outfolder=outname,isNLL=False,conts2d=conts2d)
        else:
            scanranges=scanrange.split(',')
            actual_scanranges=[]
            for s in scanranges:
                if ':' in s:
                    actual_scanranges.append([float(x) for x in s.split(':')])
                else:
                    actual_scanranges.append(float(s))
            if not collect and implicitscan is None:
                prof,toy_limit=combination.profileND(pois,actual_scanranges,nsteps,extra_outfile=extra_outfile,inclOffset=offset,ntoys=int(ntoys),first=int(first),last=int(last))
            elif not collect:
                if int(ntoys)>0:
                    raise Exception("implicit scan and toys is too much for me...")
                profs=[]
                impl_par,impl_n,impl_min,impl_max=implicitscan.split(':')
                logging.info(' '.join('repeating scan with',impl_par,'set from',impl_min,'to',impl_max,'in',impl_n,'steps'))
                for impl_x in [float(impl_min)+float(x)*(float(impl_max)-float(impl_min))/(int(impl_n)-1) for x in range(int(impl_n))]:
                    theory.setConstant(impl_par,impl_x)
                    theory.setInitialVal(impl_par,impl_x)
                    profs.append(combination.profileND(pois,actual_scanranges,nsteps,extra_outfile=extra_outfile,inclOffset=True,first=int(first),last=int(last))[0])
                prof=[]
                total_min=1e9
                for pointresults in map(list, list(zip(*profs))):
                    best=1e9
                    for x in pointresults:
                        best=min(x[-1],best)
                    total_min=min(best,total_min)
                    prof.append(pointresults[0][:-1]+(best,))
                prof=sorted([x[:-1]+((x[-1]-total_min),) for x in prof])
                toy_limit=None
            elif collect:
                if method=='collect':
                    resultsfiles=Utils.getFiles(config)
                else:
                    resultsfiles=Multicore.runParallel(parallel_jobs,cluster)
                prof,toy_limit=Utils.getResultFromFile('scan',pois,resultsfiles)
            Utils.saveResultToTree('scan',pois,prof,toy_limit,f)

            if len(pois)==1 and not parallel_job:
                Plotting.graphProfile1D('g_scan_'+poi,prof,f)
                Plotting.canvasProfile1D('c_scan_'+poi,prof,f,poi,outfolder=outname,conts2d=conts2d)
                #Plotting.graphProfile1D('c_asymtoticProb_'+poi,prof,f,isNLL=False,makeProb=True)
                if not toy_limit is None:
                    Plotting.graphToys1D('g_toyProb_'+poi,toy_limit,f)
                    Plotting.canvasProfile1D('c_prob_'+poi,prof,f,poi,outfolder=outname,toy_result=toy_limit,isNLL=False,ytitle='p value',conts2d=conts2d)

                if write_more and not collect:
                    for par in combination.all_results:
                        if par==poi:
                            continue
                        prof2=[(prof[i][0],y) for i,y in enumerate(combination.all_results[par])]
                        Plotting.graphProfile1D('g_scan_'+'_'.join([poi,par]),prof2,f,isNLL=False)
                        Plotting.canvasProfile1D('c_scan_'+'_'.join([poi,par]),prof2,f,poi,par,outfolder=outname,isNLL=False,conts2d=conts2d)
            if len(pois)==2 and not parallel_job:
                Plotting.graphProfile2D('g_scan_'+'_'.join(pois),prof,f,conts1d=conts1d)
                Plotting.canvasProfile2D('c_scan_'+'_'.join(pois),prof,f,pois[0],pois[1],outfolder=outname,conts1d=conts1d)
                #Plotting.graphProfile2D('g_asymptoticProb_'+'_'.join(pois),prof,f,isNLL=False,makeProb=True,conts1d=conts1d)
                if not toy_limit is None:
                    Plotting.graphToys2D('g_toyProb_'+'_'.join(pois),toy_limit,f)
                    Plotting.canvasProfile2D('c_prob_'+'_'.join(pois),prof,f,pois[0],pois[1],outfolder=outname,conts1d=conts1d,toy_result=toy_limit,isNLL=False,ztitle='p value')

    elif method=='fitpulls':

        print ("doBigFit: ", doBigFit)
        logging.info('doing fit and pulls')

        #pulls=combination.pulls()
        pullsEach=combination.pullEach(varyNP=True)
        

        '''
        # ________ Correlations __________
        pulls_1=combination.pullEach_poi(varyNP=True, coeff_no = 0)
        corr_1=combination.getFitResult().correlationHist()        
        corr_1.Write()
        Plotting.canvasCorrelation('c_correlation_1',corr_1,f,outname)
        
        pulls_2=combination.pullEach_poi(varyNP=True, coeff_no = 1)
        corr_2=combination.getFitResult().correlationHist()        
        corr_2.Write()
        Plotting.canvasCorrelation('c_correlation_2',corr_2,f,outname)
        
        pulls_3=combination.pullEach_poi(varyNP=True, coeff_no = 2)
        corr_3=combination.getFitResult().correlationHist()        
        corr_3.Write()
        Plotting.canvasCorrelation('c_correlation_3',corr_3,f,outname)
        
        pulls_4=combination.pullEach_poi(varyNP=True, coeff_no = 3)
        corr_4=combination.getFitResult().correlationHist()        
        corr_4.Write()
        Plotting.canvasCorrelation('c_correlation_4',corr_4,f,outname)    
        
        '''
   
        # _________ Getting the NP pulls for each pulls_each________
        pullsEachNP=combination.pullEachNP(varyNP=True)
        for t in theory.coeffs:
            pulls_coeff = pullsEachNP[t.GetName()]
            print (pulls_coeff)
            pullname = "c_pulls_"+t.GetName()
            Plotting.canvasPulls(pullname,theory.getThetaNames(),pulls_coeff,outfile=f,outfolder=outname)       

        #print ("These are the pulls: ", pulls)
        logging.info('Results when floating all (MINOS errors)')
        for t in theory.coeffs+theory.thetas:
            '''
            if t.GetName() in pulls:
                # Assuming pullsEach is a dictionary containing values for t.GetName()
                for key, values in pulls.items():
                    # Checking for infinity and formatting the pulls accordingly
                    formatted_pulls = []
                    for p in values:
                        if math.isinf(p):
                            formatted_pulls.append("999999")
                        else:
                            formatted_pulls.append(Utils.round2(p))

                # Constructing the formatted string
                formatted_string = '{} = {}_{{ {} }}^{{ {} }}'.format(key, *formatted_pulls)
                logging.info(formatted_string)
            '''
                
        if len(pullsEach)>0:
            logging.info('Results when setting all but one poi to zero (MINOS errors)')
        for t in theory.coeffs:
            if t.GetName() in pullsEach:
                # Assuming pullsEach is a dictionary containing values for t.GetName()
                for key, values in pullsEach.items():
                    # Checking for infinity
                    formatted_pulls = []
                    for p in values:
                        if math.isinf(p):
                            formatted_pulls.append("999999") # If p is infinity, just append the string "\infty"
                        else:
                            formatted_pulls.append(Utils.round2(p))  # Otherwise, round the value normally
                
                # Constructing the formatted string
                formatted_string = '{} = {}_{{ {} }}^{{ {} }}'.format(key, *formatted_pulls)
                logging.info(formatted_string)   
        
        logging.info('doing fit')
        data_histos_prefit=[]
        pred_histos_prefit=[]
        for p,m in zip(predictions,measurements):
            pred_histos_prefit+=[p.plotPrefit(f)]
            data_histos_prefit+=[m.plotPrefit(f)]
        combination.fit()
        print(combination.getFitResult())
        corr=combination.getFitResult().correlationHist()        
        corr.Write()
        Plotting.canvasCorrelation('c_correlation',corr,f,outname)
        corrPOIs,covPOIs=combination.correlationHistPOIs()
        if corrPOIs:
            corrPOIs.Write()
            covPOIs.Write()
            Plotting.canvasCorrelation('c_correlationPOIs',corrPOIs,f,outname)
            Plotting.canvasCorrelation('c_covariancePOIs',covPOIs,f,outname,log=True)

        for p,m,h_p_pre,h_m_pre in zip(predictions,measurements,pred_histos_prefit,data_histos_prefit):
            h_p_post=p.plotPostfit(f,combination.getFitResult())
            hs_bkg_post=p.plotBkgPostfit(f,combination.getFitResult())
            h_m_post=None

            #  ____Plotting____
            print ("____Plotting_____")
            if doBigFit:
                formulas=p.getPredictionStrings()
                
                preds = p.getPredictionFormulas()
                lin = p.linear_effects
                
                quad = p.quadratic_effects
                
                print ()

                pred_unc = p.uncertainties
                meas_unc = m.uncertainties

                operators = {'cll1', 'cHq3', 'clq3', 'cHl3'}

                # loop over the prediction formula for each bin
                for iBin,formula in enumerate(formulas):
                    if iBin < 10:
                        continue
                    print ("iBin: ", iBin)

                    print ("formula: ", formula)
                    
                    sm_effects = []
                    
                    #print (pred_unc)

                    for u in pred_unc:
                        if "all" in u.affected:
                            print (u.name)
                            sm_effects.append(u.releffect[iBin])
                            print ("pred_unc: ", u.releffect[iBin])
                            
                    sm_effect = 0
                    for i in sm_effects:
                        sm_effect += i[0]**2 
                        
                    sm_effect = math.sqrt(sm_effect)
                        
                    print (sm_effect)
                    
                    sm_unc = (-sm_effect * p.sm[iBin], sm_effect * p.sm[iBin])
                    meas_unc = (- m.getErr(incl_np=False)[iBin], m.getErr(incl_np=False)[iBin])
                    postfit_unc = ( -h_p_post.GetBinError(iBin+1)*p.rescaled, h_p_post.GetBinError(iBin+1)*p.rescaled)

                    print ("sm ", p.sm[iBin])
                    print ("sm uncertainty ", sm_unc )
                    print ("measurement ", m.central_values[iBin].getVal())
                    print ("measurement uncertainty ", meas_unc)
                    print("p.rescaled: ", p.rescaled )
                    print ("postfit ", h_p_post.GetBinContent(iBin+1)*p.rescaled  )
                    print ("postfit uncertainty ", postfit_unc )


                    data= {'meas': m.central_values[iBin].getVal(), 'sm': p.sm[iBin], 'cll1': 0, 'chq3': 0, 'clq3': 0, 'chl3': 0, 'postfit' : h_p_post.GetBinContent(iBin+1)*p.rescaled }

                    uncertainties = {
                        'meas': meas_unc,  
                        'sm': sm_unc,    
                        'cll1': (0.0, 0.0),
                        'cHq3': (0.0, 0.0),
                        'clq3': (0.0, 0.0),
                        'cHl3': (0.0, 0.0),
                        'postfit': postfit_unc
                    }

                    for j,op in enumerate(operators):
                        lin_effect = lin[op][iBin]
                        quad_effect = quad[op][op][iBin]
                        print ("lin_effect = lin[op][iBin]", op, lin_effect )
                        print ("quad_effect = quad[op][op][iBin]", op, quad_effect )
                        data[op] = lin_effect[0] + quad_effect[0]
                        
                        '''
                        for k in range(len(pred_unc)):
                            if pred_unc[k].name == "hist_"+op:
                                unc_name = pred_unc[k].name
                                smeft_effect = pred_unc[k].releffect[iBin]
                            

                        smeft_unc_lower = smeft_effect[0]*data[op]
                        smeft_unc_upper = smeft_effect[1]*data[op]

                        smeft_unc = (smeft_unc_lower , smeft_unc_upper )

                        print ("smeft uncertainties for ", op, ": ", smeft_unc )
                        uncertainties[op] = smeft_unc
                        '''
                        
                    print (formula)
                    print (data)
            
                    Plotting.canvasPredFormula('c_formula_bin'+str(iBin),iBin, formula, data, uncertainties, pullsEach, f,outname)
                    

            print (" m.getMeasurementCorrectionString: ", m.getMeasurementCorrectionString)
            if m.getMeasurementCorrectionString()!=None:
                h_m_post=m.plotPostfit(f,combination.getFitResult())
                
            print (" h_m_pre: ", h_m_pre)
            print (" h_p_post: ", h_p_post)
            
            nBins = h_m_pre.GetNbinsX()
            residuals = []

            for i in range(nBins):
                data_value = h_m_pre.GetBinContent(i)
                fit_value = h_p_post.GetBinContent(i)
                print ("Bin ", i, ": data=", data_value, ", pred=", fit_value)
                residuals.append((data_value - fit_value)*1000)
                
            cov_mat=measurement.getCovarianceMatrix()

            print (cov_mat)
            print ("The det:", cov_mat.Determinant())
            for i in range(measurement.nbins):
                print (' '.join(["{:.16f}".format(round(x, 5)) for x in [cov_mat[i][j] for j in range(measurement.nbins)]]))
                
            cov_mat.Invert()

            
            # Calculate χ² using matrix multiplication: χ² = r^T * V^(-1) * r
            chi2 = 0.0
            for i in range(nBins):
                for j in range(nBins):
                    chi2 += residuals[i] * cov_mat[i][j] * residuals[j]

            print("Chi-square value: ", chi2)

            # Optional: calculate degrees of freedom and reduced χ²
            #n_params = /* number of fit parameters */
            dof = nBins
            chi2_reduced = chi2 / dof

            print("Degrees of Freedom: ", dof)
            print("Reduced Chi-square: ", chi2_reduced)

            Plotting.canvasPostfit('c_postfit_'+m.name,h_m_pre,h_m_post,h_p_pre,h_p_post,outfile=f,outfolder=outname)
            #Plotting.canvasRatio('c_ratio_'+m.name,h_m_pre,h_m_post,h_p_pre,h_p_post,outfile=f,outfolder=outname)
            #Plotting.canvasPulls('c_bestfit_all',theory.getCoeffNames(),pulls,outfile=f,outfolder=outname,pois=True,rescale=True)
            Plotting.canvasPulls('c_bestfit_each',theory.getCoeffNames(),pullsEach,outfile=f,outfolder=outname,pois=True,rescale=True)    
            
            corr=combination.getFitResult().correlationHist()        
            corr.Write()
            print ("writing corr")
            Plotting.canvasCorrelation('c_correlation',corr,f,outname)
            
       
        
                
            #Plotting.canvasPulls("c_pulls_1",theory.getThetaNames(),pulls_1,outfile=f,outfolder=outname)
            #Plotting.canvasPulls("c_pulls_2",theory.getThetaNames(),pulls_2,outfile=f,outfolder=outname)
            #Plotting.canvasPulls("c_pulls_3",theory.getThetaNames(),pulls_3,outfile=f,outfolder=outname)
            #Plotting.canvasPulls("c_pulls_4",theory.getThetaNames(),pulls_4,outfile=f,outfolder=outname)
    

    elif method=='fit':
    
        print ("doBigFit: ", doBigFit)
        
        logging.info('doing fit')
        data_histos_prefit=[]
        pred_histos_prefit=[]
        for p,m in zip(predictions,measurements):
            pred_histos_prefit+=[p.plotPrefit(f)]
            data_histos_prefit+=[m.plotPrefit(f)]
        combination.fit()
        print(combination.getFitResult())
        #corr=combination.getFitResult().correlationHist()        
        #corr.Write()
        #Plotting.canvasCorrelation('c_correlation',corr,f,outname)
        corrPOIs,covPOIs=combination.correlationHistPOIs()
        if corrPOIs:
            corrPOIs.Write()
            covPOIs.Write()
            Plotting.canvasCorrelation('c_correlationPOIs',corrPOIs,f,outname)
            Plotting.canvasCorrelation('c_covariancePOIs',covPOIs,f,outname,log=True)
        
        for p,m,h_p_pre,h_m_pre in zip(predictions,measurements,pred_histos_prefit,data_histos_prefit):
            h_p_post=p.plotPostfit(f,combination.getFitResult())
            hs_bkg_post=p.plotBkgPostfit(f,combination.getFitResult())
            h_m_post=None

            #  ____Plotting____
            if doBigFit:
                formulas=p.getPredictionStrings()
                
                preds = p.getPredictionFormulas()
                lin = p.linear_effects

                pred_unc = p.uncertainties
                meas_unc = m.uncertainties

                operators = {'cll1', 'chq3', 'clq3', 'chl3'}

                # loop over the prediction formula for each bin
                for iBin,formula in enumerate(formulas):
                    print ("iBin: ", iBin)

                    print ("formula: ", formula)

                    for u in pred_unc:
                        if "sm" in u.affected:
                            sm_effect = u.releffect[iBin]
                            print ("pred_unc: ", u.releffect[iBin])
                    
                    sm_unc = (sm_effect[0] * p.sm[iBin], sm_effect[1] * p.sm[iBin])
                    meas_unc = (- m.getErr(incl_np=False)[iBin], m.getErr(incl_np=False)[iBin])
                    postfit_unc = ( -h_p_post.GetBinError(iBin+1)*p.rescaled, h_p_post.GetBinError(iBin+1)*p.rescaled)

                    print ("sm ", p.sm[iBin])
                    print ("sm uncertainty ", sm_unc )
                    print ("measurement ", m.central_values[iBin].getVal())
                    print ("measurement uncertainty ", meas_unc)
                    print("p.rescaled: ", p.rescaled )
                    print ("postfit ", h_p_post.GetBinContent(iBin+1)*p.rescaled  )
                    print ("postfit uncertainty ", postfit_unc )


                    data= {'meas': m.central_values[iBin].getVal(), 'sm': p.sm[iBin], 'cll1': 0, 'chq3': 0, 'clq3': 0, 'chl3': 0, 'postfit' : h_p_post.GetBinContent(iBin+1)*p.rescaled }

                    uncertainties = {
                        'meas': meas_unc,  
                        'sm': sm_unc,    
                        'cll1': (0.0, 0.0),
                        'chq3': (0.0, 0.0),
                        'clq3': (0.0, 0.0),
                        'chl3': (0.0, 0.0),
                        'postfit': postfit_unc
                    }

                    for j,op in enumerate(operators):
                        lin_effect = lin[op][iBin]
                        print ("lin_effect = lin[op][iBin]", op, lin_effect )
                        data[op] = lin_effect[0]
                        
                        for k in range(len(pred_unc)):
                            if pred_unc[k].name == "hist_"+op:
                                unc_name = pred_unc[k].name
                                smeft_effect = pred_unc[k].releffect[iBin]

                        smeft_unc_lower = smeft_effect[0]*data[op]
                        smeft_unc_upper = smeft_effect[1]*data[op]

                        smeft_unc = (smeft_unc_lower , smeft_unc_upper )

                        print ("smeft uncertainties for ", op, ": ", smeft_unc )
                        uncertainties[op] = smeft_unc
                        

                    print (formula)
                    print (data)

                    Plotting.canvasPredFormula('c_formula_bin'+str(iBin), iBin, formula, data, uncertainties, f,outname)
                    

            if m.getMeasurementCorrectionString()!=None:
                h_m_post=m.plotPostfit(f,combination.getFitResult())
            Plotting.canvasPostfit('c_postfit_'+m.name,h_m_pre,h_m_post,h_p_pre,h_p_post,outfile=f,outfolder=outname)
            Plotting.canvasRatio('c_ratio_'+m.name,h_m_pre,h_m_post,h_p_pre,h_p_post,outfile=f,outfolder=outname)

    elif method=='pulls':
        pulls=combination.pulls()
        pullsEach=combination.pullEach()
        pullsEachNP=combination.pullEachNP()
        
        print ("pullsEachNP: ", pullsEachNP)
        
        
        logging.info('Results when floating all (MINOS errors)')
        for t in theory.coeffs+theory.thetas:
            if t.GetName() in pulls:
                # Assuming pullsEach is a dictionary containing values for t.GetName()
                for key, values in pulls.items():
                    # Checking for infinity and formatting the pulls accordingly
                    formatted_pulls = []
                    for p in values:
                        if math.isinf(p):
                            formatted_pulls.append("999999")
                        else:
                            formatted_pulls.append(Utils.round2(p))

                # Constructing the formatted string
                formatted_string = '{} = {}_{{ {} }}^{{ {} }}'.format(key, *formatted_pulls)
                logging.info(formatted_string)
                
        if len(pullsEach)>0:
            logging.info('Results when setting all but one poi to zero (MINOS errors)')
        for t in theory.coeffs:
            if t.GetName() in pullsEach:
                # Assuming pullsEach is a dictionary containing values for t.GetName()
                for key, values in pullsEach.items():
                    # Checking for infinity
                    formatted_pulls = []
                    for p in values:
                        if math.isinf(p):
                            formatted_pulls.append("999999") # If p is infinity, just append the string "\infty"
                        else:
                            formatted_pulls.append(Utils.round2(p))  # Otherwise, round the value normally
                
                # Constructing the formatted string
                formatted_string = '{} = {}_{{ {} }}^{{ {} }}'.format(key, *formatted_pulls)
                logging.info(formatted_string)

        Plotting.canvasPulls('c_pulls',theory.getThetaNames(),pulls,outfile=f,outfolder=outname)
        Plotting.canvasPulls('c_bestfit_all',theory.getCoeffNames(),pulls,outfile=f,outfolder=outname,pois=True,rescale=True)
        Plotting.canvasPulls('c_bestfit_each',theory.getCoeffNames(),pullsEach,outfile=f,outfolder=outname,pois=True,rescale=True)
        for t in theory.coeffs:
            pulls_coeff = pullsEachNP[t.GetName()]
            print (pulls_coeff)
            pullname = "c_pulls_"+t.GetName()
            Plotting.canvasPulls(pullname,theory.getThetaNames(),pulls,outfile=f,outfolder=outname)
        
        corrPOIs,covPOIs=combination.correlationHistPOIs()
        if corrPOIs:
            corrPOIs.Write()
            covPOIs.Write()
            Plotting.canvasCorrelation('c_correlationPOIs',corrPOIs,f,outname)
            Plotting.canvasCorrelation('c_covariancePOIs',covPOIs,f,outname,log=True)
        
        corr=combination.getFitResult().correlationHist()        
        corr.Write()
        Plotting.canvasCorrelation('c_correlation',corr,f,outname)
            
    elif method=='impacts':
        pulls,impacts=combination.impacts(pois)
        Plotting.canvasImpacts(pulls,impacts,pois[0],outfile=f,outfolder=outname)

    elif method=='profilelikelihood':
        limit=combination.calcProfileLikelihood(pois)
        ftxt=open(outname+'/'+'interval_pl_'+pois[0]+'.txt','w')
        ftxt.write(','.join([str(x) for x in limit]))
        ftxt.close()

    elif method=='pca':
        if groups==None:
            grouping=[]
        else:
            grouping=[g.split(',') for g in groups.split(":")]
        h_cov,h_corr,h_ev,h_ev_abs,hs_effects=combination.PCA(grouping)
        f.cd()
        for h in h_cov,h_corr,h_ev,h_ev_abs:
            h.Write()
        for ev in hs_effects:
            for h in ev:
                h.Write()
                
    elif method=='scalepca':
        if groups==None:
            grouping=[]
        else:
            grouping=[g.split(',') for g in groups.split(":")]
        h_cov,h_corr,h_ev,h_ev_abs,hs_effects=combination.scalePCA(grouping)
        f.cd()
        for h in h_cov,h_corr,h_ev,h_ev_abs:
            h.Write()
        for ev in hs_effects:
            for h in ev:
                h.Write()
        Plotting.canvasCorrelation('h_cov',h_cov,f,outname)
        Plotting.canvasCorrelation('h_corr',h_corr,f,outname)
        Plotting.canvasCorrelation('h_ev',h_ev,f,outname)
        
    elif method=='pdfpca':
        if groups==None:
            grouping=[]
        else:
            grouping=[g.split(',') for g in groups.split(":")]
        h_cov,h_corr,h_ev,h_ev_abs,hs_effects=combination.pdfPCA(grouping)
        f.cd()
        for h in h_cov,h_corr,h_ev,h_ev_abs:
            h.Write()
        for ev in hs_effects:
            for h in ev:
                h.Write()
        Plotting.canvasCorrelation('h_cov',h_cov,f,outname)
        Plotting.canvasCorrelation('h_corr',h_corr,f,outname)
        Plotting.canvasCorrelation('h_ev',h_ev,f,outname)
    else:
        raise Exception("unkown method "+method)
    
    f.Close()

    logging.info('Method took {} seconds'.format(time.time() - start_time))
    
if __name__== "__main__":
    main()



