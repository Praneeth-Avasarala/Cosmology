# Package Architecture and Extension Guide

This guide is a technical reference for researchers and contributors adapting
the package. The root [README](../README.md) introduces the workflow and
installation; the [workflow vision](../docs/WORKFLOW_VISION.md) documents its
design intent and staged direction. This guide focuses on the interfaces and
implementation that exist today.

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

## Current reusable interfaces

### Normalized data

[`data/data_models.py`](data/data_models.py) defines the common data shapes:

- `MeasurementSet` stores an ordered observable vector, standard deviations,
  unit, source label, and metadata. An optional covariance matrix represents
  correlations between measurements; its diagonal must match the squared
  standard deviations.
- `SimulationTable` stores simulation parameter rows and their corresponding
  observable values, run identifiers, unit, and metadata.

[`data/csv_sources.py`](data/csv_sources.py) reads already-prepared CSV files
into these models. The CAMELS and SPARC readers in `data/camels_subfind.py` and
`data/sparc.py` understand source-specific layouts and transformations for the
included validation workflow. New readers should translate source fields and
units into documented quantities; research-specific cuts and derived
observables should remain explicit in the preparation code that applies them.

For example, an LSS power-spectrum vector can carry correlations between
`k`-bins directly in its measurement model:

```python
from cosmology_workflow.data import MeasurementSet

power_spectrum = MeasurementSet(
    observable="P(k)",
    values=(10.0, 6.0, 3.0),
    standard_deviations=(2.0, 1.5, 1.0),
    covariance=(
        (4.0, 0.8, 0.2),
        (0.8, 2.25, 0.3),
        (0.2, 0.3, 1.0),
    ),
    unit="illustrative units",
    source="prepared P(k) measurements",
    metadata={"k_bin_order": "low to high k"},
)
```

The numbers are illustrative. Supply the covariance estimated for the actual
data and keep its row/column order aligned with the measurement vector.

### Workflow composition and inference

[`analysis.py`](analysis.py) exposes
`run_grid_analysis`. It accepts:

- a prepared `MeasurementSet`;
- a forward-model callable receiving a parameter tuple and returning
  predictions in the same order as the measurement vector;
- an ordered mapping of parameter names to evenly spaced grid values;
- a run ID, `RunProvenance`, and output directory.

It delegates to [`inference/grid.py`](inference/grid.py), which evaluates a
uniform-prior Cartesian grid using either an independent diagonal Gaussian
likelihood or a multivariate Gaussian likelihood with the supplied covariance.
The covariance must be symmetric and positive definite; it is treated as fixed
and known. The runner writes `posterior.json` and `run_record.json`. The
record includes the measurement values and uncertainties, supplied
provenance, parameter grid, inference implementation and settings, posterior
summary, and posterior checksum.

The runner implements one specific inference method: it evaluates an evenly
spaced Cartesian parameter grid with a uniform prior and a Gaussian likelihood.
It uses the supplied covariance as fixed and known; it does not model
parameter-dependent covariance. This is useful for compact parameter spaces
where direct grid evaluation is practical, but it is not a general inference
backend. It does not provide a custom likelihood, prior, or sampler. To use
those methods, implement an inference component and call it from a runnable
workflow that records its effective settings and outputs.

For an LSS power spectrum, align the `P(k)` values, standard deviations, and
covariance rows and columns in the same `k`-bin order. If the covariance comes
from mocks, record the mock set and estimator in metadata or preparation
provenance. Apply any finite-mock correction or regularization appropriate to
the analysis before passing the matrix; the runner does not estimate or adjust
the covariance.

### Provenance

[`provenance.py`](provenance.py) provides
`DataSourceProvenance`, `InputFileProvenance`, `ComponentProvenance`, and
`RunProvenance`. The caller supplies source identities and preparation/model
details; file size and SHA-256 are optional values. The grid runner records
what is supplied and does not scan files or infer undocumented settings.
Inference identity and the selected diagonal or full-covariance Gaussian
likelihood are recorded by the runner.

The real-data preparation and inference commands are source-specific paths:
preparation writes `data_manifest.json` with source and derived-file details,
while the inference workflow writes separate holdout and SPARC summary JSON
files. Those summaries include the path-configuration record and posterior
statistics, but they are not yet combined into the generic `run_record.json`
schema. Use the generic grid runner or add an explicit composition layer when
you need one comparable record across a different set of components.

### Paths

[`paths.py`](paths.py) loads the experiment
TOML into an `ExperimentPaths` object. It resolves `project_root` relative to
the TOML file, then resolves the data and output paths relative to that root.
Current entry points accept `--config`; library functions receive resolved
paths as arguments rather than reading global configuration. The default
`configs/paths.toml` includes source-specific CAMELS and SPARC path fields as
well as general raw, processed, and run directories.

### Acquisition

Acquisition is explicit and separate from file parsing:

- `acquisition/registry.py` describes known sources and adapter availability.
- `acquisition/core.py` defines `SelectedFile` and `AcquisitionPlan`, estimates
  storage, and validates configured limits. The defaults are 500 MB for raw
  inputs and 1 GB for the combined raw and processed data footprint.
- `acquisition/sparc.py` retrieves the SPARC tables through Astroquery/VizieR.
- `acquisition/globus_camels.py` lists CAMELS collection entries, plans
  selected-file transfers, submits them to a caller-selected destination, and
  checks task status.

Provider packages are optional and loaded by the corresponding adapter calls.
Importing the acquisition package does not log in, download files, or start a
transfer. Retrieved files still need a suitable reader and preparation step
before use in an analysis. See the [simulation](../data_sources/simulations.md)
and [observation](../data_sources/observations.md) source guides for provider
and dataset references.

## Extending the implementation

When adapting the package to another research question, use the boundary that
matches the change:

1. **New file format or dataset:** add a focused reader under `data/` and map
   its output to a normalized data model where that shape applies. Keep source
   details and units explicit.
2. **New scientific preparation:** add a named function or workflow step that
   consumes reader output and returns prepared quantities. Record the
   selection, transformations, and version in provenance supplied to the run.
3. **New prediction method:** implement a callable with the parameter and
   prediction shape expected by the consuming workflow, or define a clearer
   interface if the use case needs more context than a parameter tuple.
4. **New likelihood or inference method:** implement it under `inference/`
   and provide orchestration that saves its effective configuration, outputs,
   and provenance. The existing grid runner cannot represent arbitrary
   covariance or sampler choices.
5. **New source retrieval:** add a provider under `acquisition/`; keep network
   and authentication work out of readers and module import paths. Build and
   inspect an acquisition plan before submitting remote transfers.

There are two end-to-end validation workflows in the top-level `workflows/`
directory. `synthetic_demo.py` exercises the reusable grid-analysis
composition. `prepare_camels_sparc.py` and `run_camels_sparc.py` exercise the
source-specific readers, preparation, and Cobaya inference. They show distinct
implemented paths, rather than a single interchangeable pipeline. Run
commands and input locations are documented in the [root README](../README.md).

## Reference files

- [`analysis.py`](analysis.py): generic grid
  runner and output schema.
- [`../workflows/prepare_camels_sparc.py`](../workflows/prepare_camels_sparc.py):
  CAMELS/SPARC data preparation and data manifest.
- [`../workflows/run_camels_sparc.py`](../workflows/run_camels_sparc.py):
  source-specific inference entry point and summary records.
- [`../workflows/synthetic_demo.py`](../workflows/synthetic_demo.py):
  use of the generic runner with caller-supplied provenance.
