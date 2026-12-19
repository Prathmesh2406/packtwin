# PackTwin

Age-aware thermal digital twin of a Li-ion battery module (Master's project,
Modelling, Simulation and Digital Twins).

## Set up (step 0.1)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
python -m packtwin.check_setup
pytest -q
```

## Get the data (step 0.2)

Download "5. Battery Data Set" from the NASA PCoE data set repository
(https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/)
and unzip it into `data/raw/`. `check_setup` finds B0005, B0006, B0007 and B0018
in any subfolder. Then:

```bash
python -m packtwin.nasa_data data/raw/B0005.mat
```

## What is here, and who writes what

| File | Status | Step |
| --- | --- | --- |
| `src/packtwin/nasa_data.py` | Done: loads the NASA `.mat` files into Python objects and tables | 1.1 |
| `src/packtwin/params.py` | Done: spec input values with sources; two TODOs for your datasheets | 1.6 |
| `src/packtwin/check_setup.py` | Done: checks packages and data files | 0.1, 0.2 |
| `tests/test_nasa_data.py` | Done: tests the loader on a synthetic file | 0.1 |
| `src/packtwin/thermal_models.py` | **Yours to write**: signatures and guidance only | 2.1, 2.2 |
| `notebooks/` | **Yours**: feasibility plots, features, calibration, validation, DoE, UQ, PCA | 1.2 onward |
| `cad/`, `fe/` | **Yours**: NX parts, Simcenter models, HEEDS study | 2.3 onward |

The loader is plumbing: it reads the files and does no analysis. Every plot,
model, fit and conclusion in the project is your own work. Record AI help as
your university requires.

## Folder layout

```
data/raw/        NASA .mat files (not committed)
data/processed/  your CSVs, e.g. features.csv
notebooks/       one notebook per step group
cad/  fe/        NX, Simcenter and HEEDS files
results/         figures and tables used in the report and slides
slides/
log.md           3 lines per session: built, broke, learned
```
