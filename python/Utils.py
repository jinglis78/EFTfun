"""Shared helpers for file I/O, config parsing, and numeric utilities."""

import logging
import math
import os
import re
from glob import glob


def isFile(data):
    path = data.split(':')[0].lower()
    return path.endswith('.root') or path.endswith('.yoda')


def histoExists(filename, histoname):
    if filename is None or histoname is None:
        return False
    from ROOT import TFile
    root_file = TFile(filename)
    exists = root_file.Get(histoname) is not None
    root_file.Close()
    return exists


def saveToTree(results, outfile, name='tree'):
    from array import array
    from ROOT import TTree
    outfile.cd()
    tree = TTree(name, name)
    arrays = {}
    for key in results:
        arrays[key] = array('f', [0.])
        tree.Branch(key, arrays[key], key + '/F')
    n_entries = len(results[key])
    for i in range(n_entries):
        for key in results:
            arrays[key][0] = results[key][i]
        tree.Fill()
    tree.Write()


def saveResultToTree(name, pois, result, toy_result, root_file):
    res_dict = {}
    for ip, poi in enumerate(pois):
        res_dict[poi] = [r[ip] for r in result]
    res_dict['nll'] = [r[-1] for r in result]
    if toy_result is not None:
        res_dict['pval'] = [r[-2] for r in toy_result]
        res_dict['pval_err'] = [r[-1] for r in toy_result]
    saveToTree(res_dict, root_file, 'result_tree_' + name + '_' + '_'.join(pois))


def getResultFromFile(name, pois, resultsfiles):
    from ROOT import TFile
    for resultsfile in resultsfiles:
        if not resultsfile.endswith('.root'):
            raise Exception('Need rootfile input')
    logging.info('getting results from ' + str(resultsfiles))
    result = []
    toy_result = []
    tree_name = 'result_tree_' + name + '_' + '_'.join(pois)
    for fn in resultsfiles:
        root_file = TFile(fn)
        tree = root_file.Get(tree_name)
        branch_names = [b.GetName() for b in tree.GetListOfBranches()]
        if 'pval' not in branch_names:
            toy_result = None
        for entry in tree:
            result.append(tuple(getattr(entry, p) for p in pois) + (entry.nll,))
            if toy_result is not None:
                toy_result.append(
                    tuple(getattr(entry, p) for p in pois) + (entry.pval, entry.pval_err)
                )
    return sorted(result), (sorted(toy_result) if toy_result is not None else None)


def getFiles(files):
    split_files = files.split()
    if all(os.path.exists(fn) for fn in split_files):
        return split_files
    matched = glob(files)
    for fn in matched:
        if not os.path.exists(fn):
            raise Exception("Can't find files " + str(files))
    return matched


def round2(number, digits=3):
    if number == 0:
        return 0
    if math.log10(abs(number)) > digits - 1:
        return int(round(number))
    return round(number, digits - int(math.floor(math.log10(abs(number)))) - 1)


def getOptionsAndData(data):
    if '{' in data:
        options = set(o.lower() for o in data[data.find('{') + 1:data.find('}')].split())
    else:
        options = set()
    data = data[data.find('}') + 1:].strip()
    return options, data


def readFile(filename, histoname=None, per_bin_width=True):
    if histoname is None:
        assert ':' in filename
        filename, histoname = filename.split(':')[0], filename.split(':')[1]
    filename = filename.strip()
    histoname = histoname.strip()
    if filename.lower().endswith('.root'):
        return readRoot(filename, histoname, per_bin_width)
    if filename.lower().endswith('.yoda'):
        return readYoda(filename, histoname, per_bin_width)
    raise Exception('Unsupported histogram file: ' + filename)


def readYoda(filename, histoname, per_bin_width):
    import yoda
    hist = yoda.read(filename)[histoname]
    if isinstance(hist, yoda.Scatter2D):
        points = sorted([(p.x(), p.y()) for p in hist.points()], key=lambda p: p[0])
        uncertainty = [(p.yErrs()[0] + p.yErrs()[1]) / 2 for p in hist.points()]
        contents = [p[1] for p in points]
    elif per_bin_width:
        contents = [b.height() for b in hist.bins()]
        uncertainty = [b.heightErr() for b in hist.bins()]
    else:
        contents = [b.area() for b in hist.bins()]
        uncertainty = [b.areaErr() for b in hist.bins()]
    return contents, uncertainty


def readRoot(filename, histoname, per_bin_width):
    import ROOT
    root_file = ROOT.TFile(filename)
    histo = root_file.Get(histoname)
    if not isinstance(histo, ROOT.TH1):
        logging.warning('Did not find histogram ' + histoname + ' in file ' + filename)
        return None
    n_bins = histo.GetNbinsX()
    if per_bin_width:
        contents = [histo.GetBinContent(i) / histo.GetBinWidth(i) for i in range(1, n_bins + 1)]
        uncertainty = [histo.GetBinError(i) / histo.GetBinWidth(i) for i in range(1, n_bins + 1)]
    else:
        contents = [histo.GetBinContent(i) for i in range(1, n_bins + 1)]
        uncertainty = [histo.GetBinError(i) for i in range(1, n_bins + 1)]
    return contents, uncertainty


def isListOfNumbers(data, nbins):
    tokens = data.split()
    for token in tokens:
        for number in token.split(','):
            try:
                float(number)
            except ValueError:
                return False
    if len(tokens) not in (1, nbins):
        raise Exception('List of numbers with wrong length ({}): '.format(len(tokens)) + data)
    return True


def isMCstat(theory, name):
    if re.match(theory.makeMCstatName('.+', '.*', r'\d+'), name) is not None:
        return True
    if re.match(theory.makeMCstatName('.+', ['.*', '.*'], r'\d+'), name) is not None:
        return True
    return False


def ask(question, option1=None, option2=None):
    option1 = option1 or ['yes', 'y', 'ye', '']
    option2 = option2 or ['no', 'n']
    print(question)
    choice = input().lower()
    if choice in set(option1):
        return True
    if choice in set(option2):
        return False
    print('Please respond with ' + ','.join(option1) + ' or ' + ','.join(option2))
    return ask(question, option1, option2)


def strip(s):
    return s.strip().replace('"', '').replace("'", '')


def split(sin):
    dummy = 'SPLITTINGPROTECTION'
    return [x.replace(dummy, ' ') for x in sin.replace(r'\ ', dummy).split()]


def mergeBins(values, combine, mode=1):
    """Merge consecutive bins. mode 0: identical values, 1: sum, 2: quadrature."""
    merged = [0] * len(combine)
    iold = 0
    for inew, n_combine in enumerate(combine):
        for _ in range(n_combine):
            if mode == 0:
                if merged[inew] == 0 or merged[inew] == values[iold]:
                    merged[inew] = values[iold]
                else:
                    raise AssertionError('Cannot merge unequal bin labels/values')
            elif mode == 1:
                merged[inew] += values[iold]
            elif mode == 2:
                merged[inew] = (merged[inew] ** 2 + values[iold] ** 2) ** 0.5
            else:
                raise ValueError('Unknown merge mode: ' + str(mode))
            iold += 1
    return merged


def isSymmetric(up, down, epsilon=1e-2):
    if up == 0 and down == 0:
        return True
    if up == 0 or down == 0:
        return False
    return abs(up / down + 1) < epsilon
