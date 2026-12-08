"""Reco-level background yields and associated nuisance parameters."""


class Background:
    def __init__(self, name, values):
        self.name = name
        self.nominal = values
        self.nbins = len(values)
        self.uncertainties = {}

    def getNominal(self):
        return self.nominal

    def addUncertainty(self, uncertainty):
        assert self.name in uncertainty.affected
        assert uncertainty.nbins == self.nbins
        assert uncertainty.with_nuis_par
        if uncertainty.name in self.uncertainties:
            raise Exception('Added same uncertainty twice ' + uncertainty.name)
        self.uncertainties[uncertainty.name] = uncertainty

    def getPredictionStrings(self):
        formulas = []
        for i_bin, value in enumerate(self.getNominal()):
            formula = str(value)
            for uncertainty in self.uncertainties.values():
                factor = uncertainty.getStr(i_bin)
                if factor is not None:
                    formula += '*' + factor
            formulas.append(formula)
        return formulas
