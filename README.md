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

This project is motivated by making that loop easier to carry out and compare across experiments. It provides reusable workflow components for connecting data, preparation, predictions, inference, and run records, so researchers can change their scientific choices and understand how those choices affect results. The framework supports the research process; researchers define and validate the science.

A Python toolkit for assembling reproducible research workflows from
replaceable components. Researchers bring the data and scientific choices;
the package provides common handoffs between prepared data, forward models,
inference, and run records.

The project is early-stage. Its reusable pieces are small functions and data
models, not a general-purpose workflow engine. The current grid-analysis runner
is one starting point; it assumes independent Gaussian measurement errors with
diagonal uncertainties. Researchers can replace it or add components when
their methods require different assumptions.

## What researchers plug in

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

## Package map

- `acquisition/`: explicit source discovery, planning, and provider adapters.
- `data/`: source readers and normalized data models.
- `forward/`: replaceable prediction components.
- `inference/`: likelihood and inference implementations.
- `workflows/`: runnable research pipelines; shared workflow helpers are
  modules in `cosmology_workflow/`.

The package is designed to grow from concrete use cases. Add or replace the
component that matches your research need, keep assumptions explicit, and
record the effective choices so runs can be compared and reproduced.
