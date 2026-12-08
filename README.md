# EFT-FUN for CCDY fits

This repository is the EFT fitter used for the ATLAS charged-current Drell–Yan (CCDY) SMEFT analysis. It builds a RooFit likelihood from unfolded (or reco-level) measurements and EFT templates, then fits Wilson coefficients.

## Setup

On lxplus / ATLAS:

```
setupATLAS
source ROOTstart.sh
```

Needs Python 3 with ROOT 6 (RooFit). Run commands from the repository root.

## Layout

| Path | Role |
| --- | --- |
| `bin/eftfun.py` | Command-line driver: load configs, build the model, run a method |
| `python/` | Likelihood (`Combination`), measurements, predictions, plotting |
| `processing/` | Build config folders and measurement-uncertainty snippets |
| `configs/CCDY_*` | Fit configs (one folder per campaign / systematic variation) |
| `scripts/CCDY_*` | Shell wrappers that call `eftfun.py` |
| `plotting/` | Extra pull / PCA / DYTurbo plots after a fit |

The fitter prediction is SM + linear EFT + quadratic EFT (optional `--linear` or `--quad` to keep only one piece). Unfolded channels use a multivariate Gaussian; reco-level channels use Poisson bins.

## Run an existing CCDY fit

Example (six fits: electron, muon, combined × linear+quadratic and linear-only):

```
source scripts/CCDY_u35_1d_DYTurbo_baseline_measNP/main.sh
```

Outputs go under `results/` (gitignored). Combined `mt_elmu` should be run with `--doBigFit` when you want per-bin cross-section vs Wilson-coefficient plots. `fitpulls` should produce:

- prefit / postfit comparison
- Wilson-coefficient pulls (`pullEach`)
- NP pulls vs each Wilson coefficient (`pullEachNP`)
- Wilson-coefficient correlation matrix

Older config files are still named `Tutorial_*.cfg` because they were generated from the original template; they are CCDY mT (and related) configs, not the removed WW tutorial.

## Generate a new config set

Edit `processing/configMaker.py` defaults or pass flags:

```
python processing/configMaker.py --name my_tag --templates DYTurbo_68
```

`--name` must be unique: it names `configs/CCDY_u35_1d_<name>/`, `scripts/CCDY_u35_1d_<name>/`, and the results folder. Templates live in `processing/templates/`. In each `[Measurement]` section, the `#data` / `measured` line must match the measurement you intend to fit.

Measurement uncertainty tables can be turned into config snippets with `processing/measProc.py` (usage is at the top of that file).

## Driver methods

```
./bin/eftfun.py -h
```

Typical CCDY usage:

```
./bin/eftfun.py -i configs/CCDY_u35_1d_DYTurbo_baseline_measNP/Tutorial_elmu.cfg \
  -o results/u35_DYTurbo_baseline_measNP/mt_elmu -m fitpulls --doBigFit
./bin/eftfun.py -i configs/CCDY_u35_1d_DYTurbo_baseline_measNP/Tutorial_elmu.cfg \
  -o results/u35_DYTurbo_baseline_measNP/mt_elmu_lin -m fitpulls --linear
```

Other methods: `fit`, `pulls`, `scan`, `pca`, `scalepca`, `pdfpca`, `workspace`, `impacts`.
