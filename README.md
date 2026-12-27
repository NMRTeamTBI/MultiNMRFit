# MultiNMRFit

[![Documentation Status](https://readthedocs.org/projects/multinmrfit/badge/?version=latest)](http://multinmrfit.readthedocs.io/?badge=latest)
[![Python 3.10–3.14](https://img.shields.io/badge/python-3.10--3.14-blue)](https://www.python.org/downloads/)

## What is MultiNMRFit?

MultiNMRFit is a scientific tool designed to extract quantitative information (chemical shifts, signal intensity, coupling constants, etc) by fitting a serie of 1D spectra (acquired individually or as pseudo 2D spectra).

It is one of the routine tools that we use for NMR studies of metabolic systems at the [NMR](https://www.toulouse-biotechnology-institute.fr/en/poles/equipe-rmn-2/) and [MetaSys](https://www.toulouse-biotechnology-institute.fr/en/poles/equipe-metasys/) teams of the [Toulouse Biotechnology Institute](http://www.toulouse-biotechnology-institute.fr/en/).

The code is open-source, and available under a GPLv3 license. Additional information can be found in [MultiNMRFit publication](https://doi.org/10.1101/2024.12.19.629408).

Detailed documentation can be found online at Read the Docs ([https://multinmrfit.readthedocs.io/](https://multinmrfit.readthedocs.io/)).

## Key features

* **fit series of 1D spectra** (acquired as individual 1D spectra, as a pseudo 2D spectrum, or provided as tabulated text files),
* can be used with **all nuclei** (<sup>1</sup>H, <sup>13</sup>C, <sup>15</sup>N, <sup>31</sup>P, etc),
* estimation of several parameters for each signal of interest (**intensity**, **area**, **chemical shift**, **linewidth**, **coupling constant(s)**, etc),
* several **signal models** are provided, and users can add their own models
* **semi-automated analysis** for **peak picking** and **definition of multiplicity** for each signal,
* account for **overlaps** between peaks and **zero-order baseline correction**,
* **visual inspection of the fitted curves**,
* estimation of **uncertainty** on estimated parameters (standard deviation),
* shipped as a **library** with a **graphical user interface**,
* open-source, free and easy to install everywhere where Python 3 and pip run,
* biologist-friendly.

## Quick-start

MultiNMRFit 2.1.6 requires Python 3.10–3.14. Python 3.12 is the recommended
default for a new installation. A clean environment avoids conflicts with
NumPy, pandas, SciPy and the GUI dependencies installed by other software.

### Install with Miniconda/Anaconda (Windows, macOS, Linux)

Open Anaconda Prompt on Windows, or a terminal on macOS/Linux:

```bash
conda create -n multinmrfit python=3.12 pip
conda activate multinmrfit
python -m pip install --upgrade pip
python -m pip install multinmrfit
nmrfit
```

### Install with standard Python

Windows (PowerShell; no activation required):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install multinmrfit
.\.venv\Scripts\python.exe -m multinmrfit
```

macOS/Linux:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install multinmrfit
.venv/bin/python -m multinmrfit
```

To install this source repository instead of the published PyPI release,
extract it, enter the repository directory, and replace the package install
command with `python -m pip install .` (using the same environment's Python).
For developers, `python -m pip install -e ".[test]"` enables editable installation
and tests.

### Troubleshooting

From the same Python environment, run:

```bash
python -m pip check
python -m multinmrfit --diagnose
```

The diagnostic prints dependency versions, the Python interpreter, and import
errors, including scientific and GUI dependencies. Send this output and the
full traceback when reporting a problem. Avoid manually upgrading/downgrading
only NumPy in an existing environment; create a new environment instead.

MultiNMRFit supports NumPy 1.26 and NumPy 2.x. For an optional tested legacy stack
from this repository on Python 3.12, use a fresh environment and install with
`python -m pip install -c constraints/numpy1.txt .`.
NumPy 1.26 does not support Python 3.13 or 3.14.

Existing process files (`.pkl`) keep the same format. New saves omit the private
SciPy inverse-Hessian operator (the fitted parameters and their uncertainties
are retained). The loader also handles a known SciPy version mismatch in
older files. Only open pickle files you trust. Use the original environment
if loading still fails; pickle compatibility depends on Python and
third-party packages.
Always retain exported TSV data and backups of process files.

MultiNMRFit is also available as a Python library. See the [documentation](https://multinmrfit.readthedocs.io/).

## Bug and feature requests

If you have an idea on how we could improve MultiNMRFit please submit a new *issue*
to [our GitHub issue tracker](https://github.com/NMRTeamTBI/MultiNMRFit/issues).

## Developers guide
### Contributions

Contributions are very welcome! :heart:

### Local install with pip

In development mode, run `python -m pip install -e ".[test]"` from the repository.
Run the regression tests with `python -m pytest -q`. Build distribution files with
`python -m pip install build` followed by `python -m build`.

### Build the documentation locally

Build the HTML documentation with:

```bash
$ cd doc
$ make html
```

The PDF documentation can be built locally by replacing `html` by `latexpdf`
in the command above. You will need a recent latex installation.

## How to cite

MultiNMRFit: A software to fit 1D and pseudo-2D NMR spectra. Pierre Millard, Loïc Le Grégam, Svetlana Dubiley, Thomas Gosselin-Monplaisir, Guy Lippens, Cyril Charlier, bioRxiv preprint, 2024, [doi: 10.1101/2024.12.19.629408](https://doi.org/10.1101/2024.12.19.629408).

## Authors

Pierre Millard, Cyril Charlier

## Contact

:email: charlier@insa-toulouse.fr
:email: millard@insa-toulouse.fr
