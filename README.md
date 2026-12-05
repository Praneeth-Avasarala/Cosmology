# Cosmology Research Framework

[Open the project website](https://praneeth-avasarala.github.io/Cosmology/)

Cosmological research moves through an iterative loop:

```text
Observe / collect real world data
  ↓
Develop or refine a hypothesis or theoretical model
  ↓
Generate predictions and mock observations
  ↓
Compare predictions with observations
  ↓
Infer model parameters and assess the hypothesis
  ↓
Plan the next observation or experiment
  └────────────────────────────────────→ Observe again
```

This project is a Python toolkit motivated by making this loop easier to carry out and compare across experiments. It provides reusable workflow components for connecting data, preparation, predictions, inference, and run records, so researchers can change their scientific choices, understand how those choices affect results, assemble reproducible research workflows from
replaceable components. The framework supports the research process; researchers define and validate the science.

This project is early-stage. Researchers can replace or add components when
their workflow requires different methods. 

## What researchers can plug in

For a research problem, define or select:

- **Inputs:** local or acquired data, source/release details, and file
  identifiers or checksums when available.
- **Preparation:** parsing, unit conversion, sample selection, and the
  scientific quantities to compare.
- **Prediction:** a simulation, emulator, analytic model, or other forward
  calculation.
- **Inference:** a likelihood, uncertainty model, parameter space, and
  inference method appropriate to the question.

The framework connects these pieces through explicit Python interfaces and
records the effective source, preparation, model, inference, configuration,
and results for each run. It does not choose the scientific assumptions or
infer provenance the researcher has not supplied.

```text
experiment paths and settings
        -> inputs and source records
        -> prepared measurements
        -> researcher-supplied forward model
        -> inference component
        -> posterior artifact + run_record.json
```
## Global Landscape of Astronomical Science Platforms : Useful for Cloud-based "bring-your-code-to-the-data" Workflows  

**There are roughly a dozen major cloud-based astronomical Science Platforms globally, built around the same core model: co-locating Jupyter notebooks, SQL/TAP databases, and containerized compute next to petabyte-scale survey archives.** Each major observatory or space agency operates its own platform tied to the data it produces.


|Platform|Operator|Primary Datasets & Cosmology Relevance|Compute & Storage Highlights|Access Policy|
|---|---|---|---|---|
|**[SciServer](https://heasarc.gsfc.nasa.gov/docs/sciserver/)**|Johns Hopkins University (IDIES) + NASA HEASARC|**SDSS / eBOSS**, NASA HEASARC (Chandra, Fermi, NICER), Millennium & Indra simulations|Shared interactive containers; up to **32 cores / 240 GB RAM** batch jobs; **10 GB** default persistent storage|Open worldwide via free registration|
|**[ESA Datalabs](https://datalabs.esa.int/)**|European Space Agency (ESA)|**Euclid** (Q1, Q2, ERO weak lensing & galaxy clustering), Gaia DR3, Planck, XMM-Newton, JWST/HST|**32 GB RAM** (2 cores) per instance; **100 GB** personal storage; direct mounted Euclid volumes|Open via free self-registration (proprietary data restricted to consortium)|
|**[NOIRLab Astro Data Lab](https://datalab.noirlab.edu/)**|NSF NOIRLab|**DESI** (EDR & DR1), **DES DR1/DR2**, Legacy Surveys, Gaia DR3, NSC|**3–9 GB RAM** (cloud tiers); **~1 TB** VOSpace file storage; **~250 GB** personal PostgreSQL (`MyDB`)|Open worldwide via free registration|
|**[Rubin Science Platform (RSP)](https://rsp.lsst.io/)**|Vera C. Rubin Observatory (NSF / DOE)|**Rubin / LSST** (10-year optical survey for dark energy, weak lensing, supernovae, transients)|**16–32 GB RAM** (4 cores) default notebooks; **35–40 GB** personal storage; batch & GPU allocations via proposals|Restricted to LSST data-rights holders (US, Chile, & in-kind international partners)|
|**CANFAR Science Platform**|Canadian Astronomy Data Centre (CADC)|JWST, ALMA, Gemini, CFHT, VLASS, and Canadian Rubin/Euclid mirror products|Kubernetes container orchestration (Jupyter, CARTA, X11 desktops); scalable group storage & compute|Open registration (group allocations via Canadian/collaborator projects)|
|**[MAST / TIKE](https://archive.stsci.edu/)**|Space Telescope Science Institute (STScI / NASA)|**JWST**, **Hubble (HST)**, **Roman** (upcoming dark energy space telescope), TESS, Kepler|AWS cloud-hosted JupyterHub environments co-located with S3 archive buckets|Open registration (proprietary periods apply to new observations)|
|**[NERSC (Science Gateways)](https://www.nersc.gov/)**|U.S. Dept. of Energy (Berkeley Lab)|**DESI** full production releases, **DESC** (Rubin Dark Energy Science Collaboration), CMB-S4, AbacusSummit mocks|Full supercomputing HPC (Perlmutter CPU/GPU nodes) + JupyterHub portal|Restricted to DOE-funded project allocations (e.g., DESI/DESC members)|


- **Open to anyone right now:** **[Astro Data Lab](https://datalab.noirlab.edu/)**, **[SciServer](https://heasarc.gsfc.nasa.gov/docs/sciserver/)**, **[ESA Datalabs](https://datalabs.esa.int/)**, and **[MAST](https://archive.stsci.edu/)** let you sign up for free and immediately analyze public releases (including DESI DR1, DES DR2, Euclid Q1/Q2, and SDSS).
- **Gated by collaboration/data rights:** **Rubin Science Platform** and **NERSC** require institutional data rights or collaboration membership (such as LSST DESC or DESI) to access proprietary data and heavy compute.
    
- **The "Hub-and-Spoke" Workflow:** Because every platform exposes Python APIs (`astroquery`, `pyvo`, `datalab`, `sparclclient`), you don't have to pick just one. You can use **ESA Datalabs** or **Astro Data Lab** to run heavy SQL/ADQL filters close to the raw survey disks, and pull only the reduced summary tables into whichever container has the setup you prefer.


## Package map

```text
cosmology_workflow/
├── acquisition/  source registry, selection plans, and retrieval adapters
├── data/         readers and normalized scientific data models
├── forward/      simulation-backed prediction components
├── inference/    likelihoods and inference implementations
├── analysis.py   reusable grid-analysis runner
├── holdout.py    simulation holdout utility
├── paths.py      experiment path configuration
└── provenance.py structured run provenance models

workflows/  
├── prepare_camels_sparc.py  CAMELS/SPARC preparation pipeline
├── run_camels_sparc.py      CAMELS/SPARC inference pipeline
└── synthetic_demo.py        generated-data workflow demonstration
```

The package-level exports are collected in `cosmology_workflow/__init__.py` and
the component folders' `__init__.py` files. Import those public names for
normal use; source-specific modules remain available when an implementation
detail or provider-specific option is needed. The repository-level
`workflows/` directory contains runnable research pipelines and is separate
from the reusable library components.

See the ['Recommended-setup.md'](/Recommended-setup.md) for recommended workflow setup when working with Big Data. 

The package is designed to grow from concrete use cases. Add or replace the
component that matches your research need, keep assumptions explicit, and
record the effective choices so runs can be compared and reproduced.

## Start a workflow

From the repository root, install the package in editable mode. The `real-data`
extra installs the numerical and inference dependencies used by the current
components; data files and optional acquisition clients are separate.

```bash
python -m venv .venv
.venv/bin/python -m pip install -e '.[real-data]'
```

Use the package-level data and workflow interfaces to pass normalized
measurements, your forward model and parameter grid, and provenance describing
your choices. This abbreviated example shows the interface; replace its
placeholder values and callable with those for your analysis.

```python
from cosmology_workflow.data import MeasurementSet
from cosmology_workflow import (
    ComponentProvenance,
    DataSourceProvenance,
    RunProvenance,
    run_grid_analysis,
)

measurements = MeasurementSet(
    observable="your_observable",
    values=(1.2, 1.8),
    standard_deviations=(0.2, 0.3),
    unit="your_unit",
    source="your_prepared_dataset",
)
provenance = RunProvenance(
    data_sources=(DataSourceProvenance(source_id="survey", dataset="release"),),
    preparation=ComponentProvenance(
        component_id="my_project.prepare",
        configuration={"selection": "record your choices"},
    ),
    forward_model=ComponentProvenance(
        component_id="my_project.predict",
        configuration={"model": "record your settings"},
    ),
)
run = run_grid_analysis(
    measurements,
    forward_model=my_forward_model,
    parameter_grid={"parameter": (0.5, 1.0, 1.5)},
    run_id="experiment-001",
    provenance=provenance,
    output_dir="runs/experiment-001",
)
print(run.posterior_path, run.record_path)
```

The output directory contains `posterior.json` and `run_record.json`. The run
record captures the normalized measurement vector, supplied source and
preparation provenance, forward-model details, inference settings, parameter
grid, result summary, and posterior checksum. See the
[`package architecture guide`](cosmology_workflow/PROJECT_GUIDE.md) for the
component boundaries and extension points.

## Organize experiment paths

Copy [`configs/paths.toml`](configs/paths.toml) for an experiment and edit its
paths. Entry points accept `--config path/to/experiment.toml`; relative paths
are resolved from the configured project root. Library functions accept paths
as arguments, so a workflow can also be assembled directly in Python.

## Validation examples

The included synthetic and CAMELS/SPARC runs are examples used to exercise
workflow handoffs, outputs, and provenance recording. Their scientific methods
and conclusions are specific to those demonstrations; they are not required
parts of another researcher's workflow.

- Run the synthetic workflow without astronomy data:
  `.venv/bin/python -m workflows.synthetic_demo`
- Run CAMELS/SPARC preparation and inference after obtaining its inputs:
  `.venv/bin/python -m workflows.prepare_camels_sparc --config configs/paths.toml`
  followed by `.venv/bin/python -m workflows.run_camels_sparc --config configs/paths.toml`.
  See the [simulation sources](data_sources/simulations.md) and
  [observation sources](data_sources/observations.md).

