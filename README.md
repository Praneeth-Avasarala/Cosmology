# Cosmology Research Framework

[Open the published Cosmology website](https://praneeth-avasarala.github.io/Cosmology/)

A modular Python framework for building reproducible cosmology research
workflows. The long-term vision is to help researchers connect data sources,
scientific preparation, simulations and other forward models, likelihoods,
inference, and research records through components they can replace and reuse.

The framework is early-stage. It provides a working end-to-end example and a
small set of reusable components; it is not yet a general workflow platform.

## Current implementation

The first example compares the stellar-mass versus central dark matter-mass
relation in CAMELS IllustrisTNG simulations and the SPARC galaxy sample. It
varies the `A_SN1` supernova-feedback parameter and exercises two stages:

1. Hold out a simulation run and infer its known parameter from its summaries.
2. Fit the same relation to SPARC observations with a Cobaya likelihood.

The path is implemented and runs on real source data. The holdout posterior is
broad and offset from the known value, and the observational mass estimate,
selection, covariance model, and emulator need further validation. Treat the
result as a workflow demonstration, not a robust astrophysical constraint.
Input catalogs and derived analysis tables are not included in this repo.

Current reusable pieces include:

- Common observation and simulation-summary contracts.
- CAMELS SUBFIND and SPARC table readers.
- Compact summary preparation with provenance and checksums.
- A replaceable simulation-summary interpolator, a small grid baseline, and a
  Cobaya likelihood runner.
- A synthetic example that runs without downloading astronomy data.

## Quick start

The synthetic example exercises the core workflow without CAMELS or SPARC
files or astronomy dependencies:

```bash
python -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/python -m examples.synthetic_two_stage
```

For the real-data workflow, install its optional dependencies:

```bash
.venv/bin/python -m pip install -e '.[real-data]'
```

Place the five selected CAMELS `groups_090.hdf5` catalogs in
`data/raw/camels/illustrisTNG_1P/`, their parameter metadata in
`data/raw/camels/`, and the official SPARC tables in `data/raw/sparc/`. The
required filenames are listed in
[`cosmology_workflow/workflows/real_data.py`](cosmology_workflow/workflows/real_data.py).
CAMELS catalogs are available from the [public Flatiron mirror](https://users.flatironinstitute.org/~camels/FOF_Subfind/IllustrisTNG/);
SPARC tables are available from the [official SPARC site](https://astroweb.cwru.edu/SPARC/).
No raw catalogs or rotation-curve archives are tracked here.

Then prepare the compact tables and run holdout recovery plus the SPARC fit:

```bash
.venv/bin/python -m cosmology_workflow.workflows.real_data
.venv/bin/python -m examples.run_real_camels_sparc
```

The exact environment used for the initial real-data demonstration is in
[`requirements.lock`](requirements.lock) (Python 3.14.4).

## Structure and next steps

- [`cosmology_workflow/PROJECT_GUIDE.md`](cosmology_workflow/PROJECT_GUIDE.md)
  explains package structure, logic flow, and how to reuse or extend it.
- [`ROADMAP.md`](ROADMAP.md) summarizes potential next milestones.
- `docs/` contains the published website source.

Contributions should keep source parsing, scientific transformations,
prediction, likelihoods, and workflow orchestration in their respective
package layers. Preserve units, selections, provenance, and uncertainty
assumptions when adding a dataset or observable.
