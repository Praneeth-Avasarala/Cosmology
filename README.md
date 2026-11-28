# Cosmology Research Framework

[Open the published Cosmology website](https://praneeth-avasarala.github.io/Cosmology/)

This repository contains the website source in [`docs/`](docs/) and an
extensible Python framework for assembling reproducible cosmology research
workflows.

## Framework overview

The framework keeps data acquisition, source-specific data reading,
scientific preparation, forward prediction, and inference as separate,
replaceable components. Researchers can reuse only the pieces they need or
assemble them into an end-to-end analysis. See the
[`cosmology_workflow/PROJECT_GUIDE.md`](cosmology_workflow/PROJECT_GUIDE.md)
for the package structure, current logic flow, and extension guidance. The
[`project plan`](Cosmology_Research_Framework_Project_Plan.md) records the
scientific decisions, constraints, and roadmap.

## Current example: CAMELS and SPARC

The first real-data workflow compares the stellar-mass versus central dark
matter-mass relation in CAMELS IllustrisTNG simulations and the SPARC galaxy
sample. It varies the `A_SN1` supernova-feedback parameter and runs a
simulation holdout recovery check followed by a SPARC fit.

This is an end-to-end software demonstration, not a robust astrophysical
measurement. The selected inputs and derived tables are not included in this
repository. The current SPARC mass estimator, sample selection, uncertainty
model, and three shared mass bins have documented limitations in the project
guide and plan.

## Quick start

The lightweight synthetic example exercises the basic workflow without
downloading data or installing astronomy packages:

```bash
python -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/python -m examples.synthetic_two_stage
```

For the CAMELS–SPARC example, install the optional real-data dependencies:

```bash
.venv/bin/python -m pip install -e '.[real-data]'
```

Then place the CAMELS parameter metadata at
`data/raw/camels/CosmoAstroSeed_IllustrisTNG_L25n256_1P.txt`, the five catalogs
in `data/raw/camels/illustrisTNG_1P/`, and the official SPARC tables in
`data/raw/sparc/`. The expected catalog filenames and layout are defined in
[`cosmology_workflow/workflows/real_data.py`](cosmology_workflow/workflows/real_data.py).
CAMELS files are available from the [public Flatiron catalog mirror](https://users.flatironinstitute.org/~camels/FOF_Subfind/IllustrisTNG/);
SPARC tables are available from the [official SPARC site](https://astroweb.cwru.edu/SPARC/).
No raw catalogs or rotation-curve archives are committed here.

Prepare compact summaries and run both inference stages with:

```bash
.venv/bin/python -m cosmology_workflow.workflows.real_data
.venv/bin/python -m examples.run_real_camels_sparc
```

The full resolved environment used for the initial demonstration is recorded
in [`requirements.lock`](requirements.lock) (Python 3.14.4).

## Code layout

- `cosmology_workflow/data/`: source readers and common measurement contracts.
- `cosmology_workflow/forward/`: replaceable simulation-backed predictors.
- `cosmology_workflow/inference/`: likelihoods and inference backends.
- `cosmology_workflow/workflows/`: data preparation and analysis orchestration.
- `examples/`: runnable synthetic and real-data workflows.
- `docs/`: the published website source.

## Contributing

Contributions should keep source parsing, scientific transformations,
prediction, likelihoods, and workflow orchestration in their respective
package layers. Preserve units, selection rules, provenance, and uncertainty
assumptions in code and documentation. See
[`cosmology_workflow/PROJECT_GUIDE.md`](cosmology_workflow/PROJECT_GUIDE.md)
before adding a new dataset or workflow.
