"""Wilson coefficients, nuisance parameters, and related RooFit variables."""

from ROOT import RooArgList, RooRandom, RooRealVar
import logging
import re


class Theory:
    def __init__(self, default_range=(-1e3, 1e3), theta_range=(-5, 5), stat_unc_threshold=-1):
        self.default_range = default_range
        self.coeffs = []
        self.thetas = []
        self.free_theta_names = []
        self.global_obs = {}
        self.pars = {}
        self.initial_vals = {}
        self.theta_range = theta_range
        self.stat_unc_threshold = stat_unc_threshold
        self.mapping = None

    def reset(self):
        for name, par in self.pars.items():
            par.setVal(self.initial_vals.get(name, 0.))

    def resetThetas(self):
        for name in self.getThetaNames():
            self.pars[name].setVal(self.initial_vals.get(name, 0.))

    def addCoeff(self, coeff_name, coeff_range=None):
        if coeff_range is None:
            coeff_range = self.default_range
        coeff = RooRealVar(coeff_name, coeff_name, coeff_range[0], coeff_range[1])
        self.coeffs.append(coeff)
        self.pars[coeff.GetName()] = coeff

    def addTheta(self, theta_name, theta_range=None, free=False, multiplicity=0):
        if multiplicity != 0:
            for ibin in range(multiplicity):
                self.addTheta(theta_name + '_bin' + str(ibin), theta_range, free, multiplicity=0)
            return
        existing = [t.GetName() for t in self.thetas]
        if theta_name in existing:
            if free and theta_name not in self.free_theta_names:
                raise Exception('Tried to create unconstrained uncertainty for constrained parameter ' + theta_name)
            if not free and theta_name in self.free_theta_names:
                raise Exception('Tried to create constrained uncertainty for unconstrained parameter ' + theta_name)
            return
        if theta_range is None:
            theta_range = self.theta_range
        if free:
            self.free_theta_names.append(theta_name)
        else:
            self.global_obs[theta_name] = RooRealVar(
                theta_name + '_in', theta_name + '_in', 0, theta_range[0], theta_range[1]
            )
            self.global_obs[theta_name].setConstant()
        theta = RooRealVar(theta_name, theta_name, theta_range[0], theta_range[1])
        self.thetas.append(theta)
        self.pars[theta.GetName()] = theta

    def setConstantFromCfg(self, constant, pois):
        if constant is None:
            pass
        elif constant.lower() == 'all':
            self.setConstant()
        else:
            for item in constant.split(','):
                if '=' in item:
                    name, value = [x.strip() for x in item.split('=')]
                else:
                    name, value = item, 0.
                self.setConstant(name, float(value))
                if float(value) != 0.:
                    self.initial_vals[name] = float(value)
        for poi in pois:
            self.setFloating(poi)

    def setConstant(self, coeff=None, value=0.):
        if coeff is None:
            for c in self.coeffs:
                self.setConstant(c.GetName(), 0.)
            return
        if isinstance(coeff, dict):
            for key, val in coeff.items():
                self.setConstant(key, val)
            return
        for par in self.coeffs + self.thetas:
            if par.GetName() == coeff:
                logging.info('setting {} constant to {}'.format(coeff, value))
                par.setVal(value)
                par.setConstant()
                return
        raise Exception('Did not find parameter: ' + coeff)

    def setFloating(self, coeff=None):
        if coeff is None:
            for c in self.coeffs:
                self.setFloating(c.GetName())
            return
        if isinstance(coeff, list):
            for name in coeff:
                self.setFloating(name)
            return
        for par in self.coeffs + self.thetas:
            if par.GetName() == coeff:
                logging.info('setting ' + coeff + ' floating')
                par.setConstant(False)
                for theta in self.thetas:
                    if re.match(self.makeMCstatName('.+', par.GetName(), r'\d+'), theta.GetName()):
                        theta.setConstant(False)
                    elif re.match(self.makeMCstatName('.+', [par.GetName(), '.+'], r'\d+'), theta.GetName()):
                        theta.setConstant(False)

    def useUncertainties(self, use=False):
        for theta in self.thetas:
            if use:
                theta.setConstant(False)
            else:
                theta.setVal(0.)
                theta.setConstant(True)

    def deactivateUncertainties(self, pattern=None):
        if not pattern:
            return
        for theta in self.thetas:
            if pattern == 'all' or re.match(pattern, theta.GetName()):
                logging.info('deactivating uncertainty ' + theta.GetName())
                theta.setVal(0.)
                theta.setConstant(True)

    def activateUncertainties(self, pattern=None):
        if pattern is None:
            return
        for theta in self.thetas:
            if re.match(pattern, theta.GetName()):
                theta.setConstant(False)

    def getCoeffs(self):
        return self.coeffs

    def getCoeff(self, name):
        for par in self.coeffs + self.thetas:
            if par.GetName() == name:
                return par
        raise Exception('Did not find parameter ' + name)

    def getConstantCoeffs(self):
        return [c for c in self.coeffs if c.isConstant()]

    def getNonConstCoeffs(self):
        return [c for c in self.coeffs if not c.isConstant()]

    def getConstantThetas(self):
        return [t for t in self.thetas if t.isConstant()]

    def getCoeffNames(self):
        return [c.GetName() for c in self.coeffs]

    def getThetaNames(self):
        return [t.GetName() for t in self.thetas]

    def getCoeffValues(self):
        return {c.GetName(): c.getVal() for c in self.coeffs}

    def getThetaValues(self):
        return {t.GetName(): t.getVal() for t in self.thetas}

    def getThetaArgList(self):
        arg_list = RooArgList()
        for theta in self.thetas:
            arg_list.add(theta)
        return arg_list

    def getParArgList(self):
        arg_list = RooArgList()
        for theta in self.thetas:
            arg_list.add(theta)
        for coeff in self.coeffs:
            arg_list.add(coeff)
        return arg_list

    def getPar(self, par_name):
        if par_name not in self.pars:
            raise Exception('Did not find parameter: ' + par_name)
        return self.pars[par_name]

    def getVal(self, par_name):
        return self.getPar(par_name).getVal()

    def setVal(self, par_name, val):
        self.getPar(par_name).setVal(val)

    def setInitialVal(self, par_name, val):
        self.setVal(par_name, val)
        self.initial_vals[par_name] = val
        logging.info('setting initival val for {} to {}'.format(par_name, val))

    def makeMCstatName(self, name, coeff_names, iBin):
        if isinstance(coeff_names, str):
            return 'mcstat_' + name + '_' + coeff_names + '_lin_bin' + str(iBin)
        return 'mcstat_' + name + '_' + '_'.join(coeff_names) + '_quad_bin' + str(iBin)

    def dumpPars(self):
        for par in self.coeffs + self.thetas:
            logging.info(' '.join([par.GetName(), str(par.getVal()), str(par.isConstant())]))

    def rePara(self, cs_new, mapping):
        logging.info('reparametrizing:')
        logging.info('Note: parameter range will be: ' + str(self.default_range))
        cs_old = self.getCoeffNames()
        self.coeffs = []
        for cnew in cs_new:
            if cnew in cs_old:
                raise Exception('Need new parameter name for ' + cnew)
            logging.info(cnew + ' = ' + str(mapping[cnew]))
            self.addCoeff(cnew)
        self.mapping = mapping

    def isConstant(self):
        return all(par.isConstant() for par in self.coeffs + self.thetas)

    def shuffleGlobalObs(self, central_vals):
        for name, glob_obs in self.global_obs.items():
            if not self.pars[name].isConstant():
                glob_obs.setVal(central_vals[name] + RooRandom.gaussian())

    def resetGlobalObs(self):
        for glob_obs in self.global_obs.values():
            glob_obs.setVal(0.)

    def getGlobalObs(self):
        return list(self.global_obs.values())
