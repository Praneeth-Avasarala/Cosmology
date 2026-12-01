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
└── workflows/    path loading, orchestration, and provenance records
```

The package-level exports are collected in each folder's `__init__.py`. Import
those public names for normal use; source-specific modules remain available
when an implementation detail or provider-specific option is needed.

## Current reusable interfaces

### Normalized data

[`data/data_models.py`](data/data_models.py) defines the common data shapes:

- `MeasurementSet` stores an ordered observable vector, standard deviations,
  unit, source label, and metadata. Its uncertainty representation is
  diagonal; it does not represent a covariance matrix.
- `SimulationTable` stores simulation parameter rows and their corresponding
  observable values, run identifiers, unit, and metadata.

[`data/csv_sources.py`](data/csv_sources.py) reads already-prepared CSV files
into these models. The CAMELS and SPARC readers in `data/camels_subfind.py` and
`data/sparc.py` understand source-specific layouts and transformations for the
included validation workflow. New readers should translate source fields and
units into documented quantities; research-specific cuts and derived
observables should remain explicit in the preparation code that applies them.

### Workflow composition and inference

[`workflows/grid_analysis.py`](workflows/grid_analysis.py) exposes
`run_grid_analysis`. It accepts:

- a prepared `MeasurementSet`;
- a forward-model callable receiving a parameter tuple and returning
  predictions in the same order as the measurement vector;
- an ordered mapping of parameter names to evenly spaced grid values;
- a run ID, `RunProvenance`, and output directory.

It delegates to [`inference/grid.py`](inference/grid.py), which evaluates a
uniform-prior Cartesian grid using an independent diagonal Gaussian
likelihood. The runner writes `posterior.json` and `run_record.json`. The
record includes the measurement values and uncertainties, supplied
provenance, parameter grid, inference implementation and settings, posterior
summary, and posterior checksum.

This is a small baseline for grid-scale analyses, not a generic inference
backend interface. It does not accept a caller-defined likelihood, covariance,
prior, or sampler. For those cases, implement the appropriate inference
component and an orchestration function that records its effective settings.

### Provenance

[`workflows/provenance.py`](workflows/provenance.py) provides
`DataSourceProvenance`, `InputFileProvenance`, `ComponentProvenance`, and
`RunProvenance`. The caller supplies source identities and preparation/model
details; file size and SHA-256 are optional values. The grid runner records
what is supplied and does not scan files or infer undocumented settings.
Inference identity and the baseline grid settings are recorded by the runner.

The real-data preparation and inference commands are source-specific paths:
preparation writes `data_manifest.json` with source and derived-file details,
while the inference example writes separate holdout and SPARC summary JSON
files. Those summaries include the path-configuration record and posterior
statistics, but they are not yet combined into the generic `run_record.json`
schema. Use the generic grid runner or add an explicit composition layer when
you need one comparable record across a different set of components.

### Paths

[`workflows/path_config.py`](workflows/path_config.py) loads the experiment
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

There are two end-to-end validation paths in `examples/`. The synthetic
example exercises the reusable grid-analysis composition. The CAMELS/SPARC
example exercises source-specific readers, preparation, and Cobaya inference.
They show distinct implemented paths, rather than a single interchangeable
pipeline; their commands and required inputs are summarized in
[`examples/README.md`](../examples/README.md).

## Reference files

- [`workflows/grid_analysis.py`](workflows/grid_analysis.py): generic grid
  runner and output schema.
- [`workflows/real_data.py`](workflows/real_data.py): CAMELS/SPARC data
  preparation and data manifest.
- [`examples/run_real_camels_sparc.py`](../examples/run_real_camels_sparc.py):
  source-specific inference entry point and summary records.
- [`examples/synthetic_two_stage.py`](../examples/synthetic_two_stage.py):
  use of the generic runner with caller-supplied provenance.
