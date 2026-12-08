# EFT-FUN for CCDY fits

This repository is the EFT fitter used for the ATLAS charged-current Drell–Yan (CCDY) SMEFT analysis. From theory and unfolding histograms it can produce the numbers that go into fit configs, run the RooFit fit, and draw ATLAS-style plots of the results.

The prediction in each bin is SM + linear EFT + quadratic EFT (use `--linear` or `--quad` to keep only one piece). Unfolded channels use a multivariate Gaussian; reco-level channels use Poisson bins.

## Setup

On lxplus / ATLAS, from the repository root:

```
setupATLAS
source ROOTstart.sh
```

Needs Python 3 with ROOT 6 (RooFit). Histogram paths in `plotting/` currently point at EOS; edit those paths if you run locally.

## Layout

| Path | Role |
| --- | --- |
| `bin/eftfun.py` | Load configs, build the likelihood, run a fit method |
| `python/` | Likelihood (`Combination`), measurements, predictions, in-fit plotting |
| `processing/` | Turn printed numbers and templates into a `configs/` + `scripts/` folder |
| `processing/templates/` | Master `mt_*.cfg` (SM, data, EFT, uncertainties) and `Tutorial_*.cfg` (fit steering) |
| `configs/CCDY_*` | One fit campaign per folder |
| `scripts/CCDY_*` | Shell wrappers that call `eftfun.py` |
| `plotting/` | Histogram → config-line printouts, and ATLAS-style plots of fit results |

A fit uses two config layers. The file you pass to `-i` is a **steering** config (`Tutorial_el.cfg`, …) whose `measurement_configs =` line points at one or more **measurement** configs (`mt_el.cfg`, …). Older files keep the `Tutorial_` prefix from the original template; they are CCDY mT configs, not a WW tutorial.

## End-to-end workflow

```
histograms  →  printed numbers  →  templates / configs  →  eftfun.py  →  results/*.root
                                                                      ↘ validation scripts (injection, clipping, PCA, …)
                                                                      ↘ ATLAS-style plots
```

### 1. Histograms → numbers for the measurement config

Nothing overwrites `processing/templates/` automatically. Scripts **print** space-separated bin values (and often the exact config syntax) so you can paste them into `mt_{el,mu,elmu}.cfg`.

In `[Measurement]`:

| Line | What it is | Where the numbers come from |
| --- | --- | --- |
| `sm =` | SM prediction in the likelihood (DYTurbo for the baseline) | `plotting/mc_comp.py` (`dyturbo: measured = …`); also `plotting/processDyTurbo.py` (`sm_<nominal> = …`) |
| `renorm_sm =` | SM histogram used to renormalise EFT templates (`{abs renorm}` linear/quadratic effects). Must be the MadGraph SM in the same binning as those templates | MadGraph SMEFT file used in `plotting/mc_comp.py` (`hist_mt_{el,mu}_inc_SM_comb`) |
| `measured =` | Unfolded data, or Asimov (= `sm`) | **Asimov / MC:** same DYTurbo/Sherpa/Powheg printout as `sm`. **Data:** `processing/measProc.py` `getXs()` from the unfolding tables, or `Processor.dataConfig()` (hardcoded data values) |

Theory systematics in `[Prediction Uncertainties]` (`{sm} scale = {rel lin keepnorm} …`) are printed by:

- `plotting/processDyTurbo.py` — DYTurbo PDF, scale, αs, EW, …
- `plotting/xsExtractorSherpa_el.py` / `xsExtractorSherpa_mu.py` — Sherpa theory variations

Experimental uncertainties in `[Measurement Uncertainties]` come from `processing/measProc.py` (unfolded systematics tables → `*_uncs.cfg` snippets). Usage is at the top of that file.

Linear and quadratic EFT rows are the MadGraph templates, written as `{abs renorm}` so the fitter scales them with `renorm_sm`.

### 2. Templates → a runnable config folder

After the `mt_*.cfg` templates contain the numbers you want:

```
python processing/configMaker.py --name my_tag --templates DYTurbo_68
```

`--name` must be unique: it names `configs/CCDY_u35_1d_<name>/`, `scripts/CCDY_u35_1d_<name>/`, and the results folder. `--templates` is a subfolder of `processing/templates/` that holds the three `mt_{el,mu,elmu}.cfg` files (e.g. `DYTurbo`, `DYTurbo_68`, `Sherpa`).

`configMaker.py` copies steering configs and measurement configs, can write data / injection / clipping / scale-PCA variants (`processing/processingUtils.py`), and writes the run scripts. Check that `measured` matches the dataset you intend (Asimov vs data).

Uncomment the corresponding `processor.*Config(...)` calls in `configMaker.py` when you need injection, clipping, or scale-PCA configs; they are generated from the same `mt_*.cfg` templates. `makeScriptsDir()` always copies the shell wrappers from `processing/templates/scripts/` (`main.sh`, `main_data.sh`, `injection.sh`, `clipping.sh`, `doScalePca.sh`, `scale_el.sh`, …).

### 3. Fit

```
source scripts/CCDY_u35_1d_DYTurbo_baseline_measNP/main.sh
```

That runs six fits: electron, muon, combined × linear+quadratic and linear-only. Outputs go under `results/` (gitignored).

Typical driver calls:

```
./bin/eftfun.py -h

./bin/eftfun.py -i configs/CCDY_u35_1d_DYTurbo_baseline_measNP/Tutorial_elmu.cfg \
  -o results/u35_DYTurbo_baseline_measNP/mt_elmu -m fitpulls --doBigFit
./bin/eftfun.py -i configs/CCDY_u35_1d_DYTurbo_baseline_measNP/Tutorial_elmu.cfg \
  -o results/u35_DYTurbo_baseline_measNP/mt_elmu_lin -m fitpulls --linear
```

Use `--doBigFit` on combined `mt_elmu` for per-bin cross-section vs Wilson-coefficient plots. `fitpulls` should produce prefit/postfit, Wilson-coefficient pulls (`pullEach`), NP pulls vs each coefficient (`pullEachNP`), and the coefficient correlation matrix.

Other methods: `fit`, `pulls`, `scan`, `pca`, `scalepca`, `pdfpca`, `workspace`, `impacts`.

Expected (Asimov) vs data is a separate pair of scripts: `main.sh` vs `main_data.sh` (`Tutorial_*_data.cfg`).

### 4. Validation checks (scripted)

The same campaign folder can run a set of checks without editing the fitter. Enable the config generators in `configMaker.py`, then source the matching script. These are the usual CCDY validations, not a separate test framework:

| Check | What it does | How to run |
| --- | --- | --- |
| Injection | Replace `measured` with SM + injected Wilson coefficient (`c = 1, 0.1, 0.01`) and confirm the fit recovers it | `injection.sh` → `plotting/pullmaker_injectionTest.py` |
| Clipping / high-\(m_T\) | Drop the highest bins one at a time (or the lowest, `highmassConfig`) and watch the limits | `clipping.sh` → `plotting/clipping.py` |
| Scale PCA | Decompose DYTurbo scale variations (`-m scalepca`), then refit with 1–6 eigenvectors vs the original 6-point envelope | `doScalePca.sh`, then `scale_{el,mu,elmu}.sh` → `pcaPlotter.py`, `pullmaker_pca.py` |
| Generator | Fit Sherpa or Powheg SM (`--templates Sherpa`, or the `*_Powheg` / `*_Sherpa` campaigns) instead of DYTurbo | same `main.sh` on that config folder |
| Charge | Separate \(W^+\) / \(W^-\) templates (`DYTurbo_plus` / `DYTurbo_minus`) | `plotting/pmRatio.py` |
| Uncertainty breakdown | Refits with prediction or measurement pieces switched off (`*_noPred`, `*_noMeasStat`, …) | dedicated `CCDY_*` folders already in `configs/` |

`processing/errorRatio.py` turns stored pull/limit numbers into comparison tables (e.g. 68% vs 90%, measurement-only vs baseline). It is a post-hoc helper, not part of generating configs.

None of this is wired to CI. Automation is the generated shell scripts: one `source scripts/CCDY_u35_1d_<name>/<check>.sh` per check.

### 5. Results → ATLAS-style plots

The fitter already writes ROOT canvases into `results/<outname>/` and `<outname>.root` (ATLAS style macros live in `python/` and `plotting/`).

`plotting/` scripts reload those ROOT files (and some histogram inputs) and redraw paper-style figures. They use `plotting/plottingUtils.py` (`Plotter`: bin labels, `SetAtlasStyle`, ATLAS label). Point `Plotter.results_folder` and `Plotter.outdir` at the campaign you just ran.

| Script | Typical plot |
| --- | --- |
| `pullmaker.py` (and `pullmaker_comb.py`, `_95.py`, `_injectionTest.py`, …) | Wilson-coefficient pulls, lin vs lin+quad, channels |
| `makeEFTLimitTables.py` | Limit / interval tables from the same pull canvases |
| `impactPlots.py` | SMEFT impact on the mT spectrum |
| `mc_comp.py` | DYTurbo / Sherpa / Powheg / MadGraph SM comparison |
| `processDyTurbo.py` | DYTurbo theory-uncertainty breakdown |
| `pcaPlotter.py`, `pullmaker_pca.py` | Scale/PDF PCA |
| `clipping.py` | High-\(m_T\) clipping tests |
| `pmRatio.py` | Charge-separated ratios |

`processing/cpFiles.py` copies selected result PDFs into the analysis-note figures directory on EOS.

## What else is in the tree

Most of `configs/CCDY_*` and `scripts/CCDY_*` is a **dated archive** of past campaigns (PDF recipes, expected vs data, generator swaps). The live path is a new `--name` from `configMaker.py`, or the current baseline `CCDY_u35_1d_DYTurbo_baseline_measNP`.

| Path | Role relative to the workflow |
| --- | --- |
| `configs/CCDY_top_*`, `scripts/CCDY_top_*` | Older **top-quark** CCDY setups, not the u35 mT baseline |
| `processing/measUncs/`, `measUncs_pm/` | Input tables for `measProc.py` (central and charge-separated) |
| `processing/test/` | Example `*_uncs.cfg` snippets from `measProc.py` |
| `CCDY_1d/` | Leftover local ROOT output; not an input to the fitter |
| `python/Atlas*.C` | ATLAS style, also duplicated under `plotting/` |

Histogram ROOT files themselves live on EOS (paths hardcoded in `plotting/`), not in git.
