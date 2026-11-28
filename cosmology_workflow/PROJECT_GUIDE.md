# Cosmology Workflow Guide

This guide explains the package's current research example, how its code is
organized, how data moves through it, and how to adapt the same structure to
other cosmology problems. It is intended for researchers who want to reuse
individual pieces as well as contributors extending the package.

For the scientific decision record, resource constraints, and current
milestones, see [`../Cosmology_Research_Framework_Project_Plan.md`](../Cosmology_Research_Framework_Project_Plan.md).
For commands to prepare data and run the current example, see [`../README.md`](../README.md).

## Current problem

The working example asks how CAMELS IllustrisTNG simulations compare with
nearby disk galaxies in the SPARC sample for the relation between total
stellar mass and dark matter mass inside the stellar half-mass radius. It
varies the CAMELS supernova feedback parameter `A_SN1`, holding the other
simulation settings fixed.

It is a demonstration of the data-to-inference workflow, not a robust
astrophysical measurement. The current likelihood uses three stellar-mass
bins shared by the selected runs and SPARC. The SPARC central mass is an
approximate spherical-equivalent estimate from rotation-curve component
velocities. Its sample selection is stricter than the published coverage cut,
and its covariance model is an initial approximation. The holdout recovery is
broad and has a posterior mean offset from the known value. These results are
useful diagnostics of the workflow, not evidence of precise parameter
recovery.

## Package structure

```text
cosmology_workflow/
├── acquisition/ source discovery, preflight, transfer, and local data cache (future)
├── data/        source readers, normalized data contracts, generic CSV readers
├── forward/    simulation-backed prediction components
├── inference/  likelihoods and inference backends
├── workflows/  operations that connect data, predictions, and inference
└── PROJECT_GUIDE.md
```

### `data/`: source formats and common data shapes

- [`data/contracts.py`](data/contracts.py) defines `MeasurementSet` and
  `SimulationTable`, lightweight contracts for normalized observations and
  simulation summaries.
- [`data/camels_subfind.py`](data/camels_subfind.py) reads the CAMELS HDF5
  catalog fields needed for the current example, converts units, applies the
  selected-galaxy cuts, and computes binned medians.
- [`data/sparc.py`](data/sparc.py) reads SPARC Table 1 and Table 2 and derives
  the per-galaxy central dark matter estimate used in this example.
- [`data/csv_sources.py`](data/csv_sources.py) reads generic, already-prepared
  CSV tables into the common contracts.

Source readers know about file formats, source column names, units, and
source-specific selection. They should convert these into clear quantities
before handing results to downstream components.

### Future `acquisition/`: retrieve and stage source files

Data acquisition is a planned package capability, separate from `data/`
parsing. A future acquisition layer can provide reusable connectors for
different sources and transport methods, such as direct HTTPS, Globus, archive
APIs, or user-supplied local files. Its job should be to discover candidate
files, inspect metadata and sizes before transfer, enforce storage limits,
retrieve approved inputs, verify checksums when available, and record
provenance. It should hand local staged files to source readers; it should
not contain format-specific scientific parsing or observable derivation.

Keep acquisition providers replaceable behind a small interface. A source
definition should say what files are needed and how to identify them; a
provider should say how to locate and transfer them. Workflows should be able
to use an already-staged local file without requiring network access. Network
authentication and downloads should happen only when an acquisition action is
explicitly invoked, never during package import.

### `forward/`: map simulation inputs to predictions

- [`forward/simulation.py`](forward/simulation.py) contains the current
  replaceable summary interpolator. It predicts a summary statistic between
  precomputed simulation parameter points; it does not run a cosmological
  simulation.

This is the boundary between simulation-derived summaries and quantities the
likelihood can compare with observations. A more capable emulator can replace
the baseline while keeping the data and likelihood interfaces stable.

### `inference/`: compare predictions with measurements

- [`inference/grid.py`](inference/grid.py) provides a small Gaussian grid
  posterior for simple examples.
- [`inference/cobaya_sparc.py`](inference/cobaya_sparc.py) implements the
  current multibin Gaussian likelihood and a Cobaya MCMC runner.

The likelihood consumes prepared summaries; it should not parse raw CAMELS or
SPARC files. Priors, observable definitions, and uncertainty assumptions
should stay explicit and be recorded with each analysis.

### `workflows/`: assemble reusable steps into a research run

- [`workflows/real_data.py`](workflows/real_data.py) reads approved raw inputs
  and creates compact, binned CSV tables plus a checksum and provenance
  manifest in `data/processed/`.
- [`workflows/holdout.py`](workflows/holdout.py) separates simulation runs
  into training and held-out sets to support recovery checks.

Workflow modules coordinate components. They should remain readable
end-to-end recipes rather than become sources of new parsing or inference
algorithms.

## Current logic flow

```text
CAMELS HDF5 catalogs
  -> convert catalog units and select simulated galaxies
  -> calculate M_DM(<R*,1/2>) versus M*
  -> bin medians separately for each A_SN1 run
                                  \
                                   -> compare the common binned relations
                                  /   with a Gaussian covariance model
SPARC Table 1 + Table 2          -> Cobaya MCMC for A_SN1
  -> inclination/radius/quality selection
  -> estimate M* and central M_DM per galaxy
  -> bin the observed relation and estimate its covariance
```

The process has two uses of the same simulation summaries and likelihood:

1. **Holdout recovery:** leave out the known `A_SN1=0.5` run, predict its
   binned relation from the other four runs, and use that relation as
   pseudo-observed data. This is a check on interpolation and parameter
   recovery for this small simulation set.
2. **SPARC fit:** compare the simulation predictions with the observed binned
   relation using the same likelihood and infer `A_SN1` under a uniform prior
   over the simulated range.

To rerun from the project root:

```bash
.venv/bin/python -m cosmology_workflow.workflows.real_data
.venv/bin/python -m examples.run_real_camels_sparc
```

Raw source files belong in `data/raw/` and are excluded from version control.
Derived compact tables and their provenance belong in `data/processed/`.
Sampler chains and run-specific outputs belong under `runs/` and are ignored.

## Reuse this setup for another problem

Keep the same boundaries even when the scientific question changes:

1. **Choose matching observables.** Define the physical quantity, units,
   sample cuts, and measurement process for simulations and observations.
   Write down any approximations before preparing a likelihood.
2. **Add source adapters.** Add a reader under `data/` for each new source.
   Convert source-native columns and units into normalized quantities, and
   preserve source paths, release details, selections, and checksums.
   When adding automated retrieval, add a provider under the future
   `acquisition/` layer rather than mixing downloads into the reader.
3. **Prepare compact summaries.** Add a clearly named preparation function
   or workflow that transforms raw catalogs into per-object and/or binned
   tables. Keep reusable source reading separate from a problem-specific
   summary definition when possible.
4. **Build or choose a forward component.** Use the simulation summaries to
   predict the selected observables over parameter space. Validate with
   withheld simulations before fitting real data. Replace the simple
   interpolator when the parameter dimension or accuracy requires it.
5. **Specify the likelihood.** Match the predicted and observed data vectors,
   include uncertainty and covariance, and keep priors explicit. Add nuisance
   parameters or observational effects when the data require them.
6. **Assemble a workflow.** Add an entry point under `workflows/` or `examples/`
   that connects the readers, preparation, forward prediction, and inference.
   Store configuration, checksums, software versions, diagnostics, and output
   summaries with the run.

Possible next applications could swap SPARC for another galaxy sample, replace
the central-mass relation with a size–mass or stellar-mass-function summary,
or use a different simulation suite. Each change should state whether it
changes the data source, observable, likelihood, or inference backend. Avoid
changing several of these simultaneously until the new path is validated.

## Maintenance conventions

- Keep modules focused on one layer: source parsing in `data/`, prediction in
  `forward/`, likelihood and samplers in `inference/`, orchestration in
  `workflows/`.
- Prefer source-specific adapters that produce documented quantities over
  hard-coding source details into a likelihood.
- Keep source discovery and file transfer separate from file parsing and
  scientific preparation. Preflight sizes, enforce storage caps, support
  local-file inputs, and record checksums and provenance for retrieved data.
- Preserve units, selection rules, assumptions, and provenance alongside
  derived tables.
- Record important scientific and architecture decisions in the project
  plan. Update this guide when package structure, current logic flow, or the
  recommended extension path changes.
- Keep demonstration results clearly separated from validated scientific
  conclusions; record known limitations where users encounter the workflow.
