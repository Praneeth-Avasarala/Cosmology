# Cosmology Research Framework

> [!TIP]
> **Best Experience:** Open the [Interactive Project Web page](https://praneeth-avasarala.github.io/Cosmology/) in a **split tab** or side-by-side window so you can follow along with the repository code and documentation at the same time.

Cosmological research moves through an iterative loop:

```mermaid
block-beta
    columns 3
    space A["Observe / collect<br/>real-world data"] space
    space space space
    F["Plan next observation<br/>or experiment"] space B["Develop or refine<br/>hypothesis / model"]
    space center(("Research Loop")) space
    E["Infer parameters &<br/>assess hypothesis"] space C["Generate predictions &<br/>mock observations"]
    space space space
    space D["Compare predictions<br/>with observations"] space

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -- "Observe again" --> A

    style center fill:#e8eef5,stroke:#2b5b84,stroke-width:2px,color:#111111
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

<details>

<summary><h2>Package map<h2></summary>

```text
cosmology_workflow/
├── acquisition/  source registry, selection plans, and retrieval adapters
├── data/         readers and normalized scientific data models
├── forward/      simulation-backed prediction components
├── inference/    likelihoods and inference implementations
├── analysis.py   reusable grid-analysis runner
├── plotting.py   useful plotting functions to visualize data
├── holdout.py    simulation holdout utility
├── paths.py      experiment path configuration
└── provenance.py structured run provenance models


examples/  
├── prepare_camels_sparc.py  CAMELS/SPARC preparation pipeline
├── run_camels_sparc.py      CAMELS/SPARC inference pipeline
└── synthetic_demo.py        generated-data workflow demonstration
```

The package-level exports are collected in `cosmology_workflow/__init__.py` and
the component folders' `__init__.py` files. Import those public names for
normal use; source-specific modules remain available when an implementation
detail or provider-specific option is needed. The repository-level
`examples/` directory contains runnable research pipelines and is separate
from the reusable library components.


The package is designed to grow from concrete use cases. Add or replace the
component that matches your research need, keep assumptions explicit, and
record the effective choices so runs can be compared and reproduced.

</details>

<details>

<summary><h2>Start a workflow<h2></summary>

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

<details>

<summary><h3>0. Decide on the research problem. Scan the existing literature landscape<h3></summary>

#### [ArXiv](https://arxiv.org/archive/)

- Archives
    - [Astrophysics](https://arxiv.org/archive/astro-ph) (astro-ph)
    - [General Relativity and Quantum Cosmology](https://arxiv.org/archive/gr-qc) (gr-qc)
    - High Energy physics
	    - [High Energy Physics - Experiment](https://arxiv.org/archive/hep-ex) (hep-ex)
	    - [High Energy Physics - Lattice](https://arxiv.org/archive/hep-lat) (hep-lat)
	    - [High Energy Physics - Phenomenology](https://arxiv.org/archive/hep-ph) (hep-ph)
	    - [High Energy Physics - Theory](https://arxiv.org/archive/hep-th) (hep-th)
    - [Physics](https://arxiv.org/archive/physics) (physics)
    - [Quantum Physics](https://arxiv.org/archive/quant-ph) (quant-ph)

#### [Monthly Notices of the Royal Astronomical Society](https://academic.oup.com/mnras)

#### [Nature](https://www.nature.com/)

</details>

<details>

<summary><h3>1. Define input/output data paths<h3></summary>


```python
from cosmology_workflow import load_path_config
```

</details>

<details>

<summary><h3>2. Download, plot, visualize and save the required data<h3></summary>

```python
from cosmology_workflow.acquisition import AcquisitionPlan
from cosmology_workflow import apply_space_style
```

See the [simulation sources](data_sources/simulations.md) and [observation sources](data_sources/observations.md).


See the ['Recommended-setup.md'](/Recommended-setup.md) for recommended workflow 
setup when working with Big Data.

</details>

<details>

<summary><h3>3. Process the downloaded data and Prepare it for Inference<h3></summary>

```python
from cosmology_workflow.data
```
</details>

<details>

<summary><h3>4. Perform Inference & record decisions, data provenance, methods & results<h3></summary>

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
grid, result summary, and posterior checksum.

</details>

</details>


<details>

<summary><h2>Organize experiment paths<h2></summary>

Copy [`configs/paths.toml`](configs/paths.toml) for an experiment and edit its
paths. Entry points accept `--config path/to/experiment.toml`; relative paths
are resolved from the configured project root. Library functions accept paths
as arguments, so a workflow can also be assembled directly in Python.

</details>

<details>

<summary><h2>Examples<h2></summary>

The included synthetic and CAMELS/SPARC runs are examples used to exercise
workflow handoffs, outputs, and provenance recording. Their scientific methods
and conclusions are specific to those demonstrations; they are not required
parts of another researcher's workflow.

- Run the synthetic workflow without astronomy data:
  `.venv/bin/python -m examples.synthetic_demo`
- Run CAMELS/SPARC preparation and inference after obtaining its inputs:
  `.venv/bin/python -m examples.prepare_camels_sparc --config configs/paths.toml`
  followed by `.venv/bin/python -m examples.run_camels_sparc --config configs/paths.toml`.

</details>

