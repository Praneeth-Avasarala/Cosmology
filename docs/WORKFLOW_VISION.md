# Reusable workflow vision

## Purpose

This project should help researchers assemble reproducible research workflows
from components they can replace. The framework owns the handoffs, run
configuration, provenance, and artifacts. Researchers own the scientific
choices: source selection, parsing, sample selection, observable definitions,
forward models, likelihoods, inference methods, and interpretation.

Example science is there to exercise the workflow and show how components fit
together. It is not a claim that the included observable or method is the right
choice for another research question.

## Intended workflow shape

Keep the first version as an explicit, inspectable sequence:

```text
configuration
    -> acquire or locate inputs
    -> read and normalize source data
    -> prepare analysis inputs
    -> predict or simulate
    -> infer or compare
    -> write results, provenance, and run record
```

Each stage should have a clear input and output interface. A researcher should
be able to replace a stage while the downstream handoffs remain stable. Source
access stays explicit; importing a workflow must not trigger network access or
authentication. Local files remain a supported input path.

The workflow layer coordinates components and records what ran. It should not
decide scientific cuts, units, likelihoods, or interpretation. Those choices
belong in named, configurable components and must appear in the run record.

## Design principles

- Prefer ordinary Python functions and small data models before adding a
  plugin registry or a workflow DSL.
- Keep acquisition, source parsing, scientific preparation, prediction,
  inference, and output writing in separate layers.
- Make component substitution explicit through function arguments or a small
  configuration object; avoid hidden global state and implicit downloads.
- Keep experiment-specific paths in a TOML configuration loaded by the entry
  point and passed into workflow functions. Record the resolved paths and
  configuration checksum with each run.
- Validate handoffs at boundaries and give errors that identify the failed
  stage and missing requirement.
- Save the effective configuration, component identifiers, input provenance,
  outputs, and warnings with every run so a researcher can reproduce or audit
  it.
- Keep workflow execution independent of scientific correctness. Domain
  researchers validate scientific assumptions and methods for their use case.
- Add abstractions when a second real use case needs them; do not build a
  general scheduler, distributed execution system, or plugin marketplace now.

## Immediate milestone: comparable experiment records

Add a small grid-analysis runner that accepts an already-normalized
`MeasurementSet`, a replaceable forward-model callable, an explicit parameter
grid, and structured provenance. Each run record should capture:

- data source identifiers, dataset/release, locator, and available raw-file
  paths, sizes, and checksums;
- preparation, forward-model, and inference component identifiers and their
  effective configuration;
- the normalized measurement values, uncertainties, observable, unit, and
  source metadata;
- the parameter grid, posterior summary, and output artifact checksums.

The workflow runner knows which inference implementation it invokes and
records that automatically. The caller must identify its source and
preparation components; the workflow must not guess scientific provenance.
Source releases, software versions, and file checksums are recorded when the
caller supplies them; the runner does not scan arbitrary source paths or infer
preparation settings.
Refactor `examples/synthetic_two_stage.py` to use the shared runner for both
stages, supplying distinct provenance records where their preparation or
model differs.

This milestone is complete when every synthetic run writes a self-describing
record under `runs/` that can be compared by run ID and exposes the data
source, preparation, model, inference method, effective settings, result, and
artifacts without relying on console text. It checks software handoffs and
experiment bookkeeping; it makes no claim about scientific accuracy.

Experiment locations live in `configs/paths.toml` by default. Researchers can
copy it per experiment; entry points load the selected file once and pass
resolved paths to preparation and inference functions. Library components
receive paths as arguments rather than importing a global path singleton.

## Follow-on milestones

1. Add a comparison utility that reads run records, groups compatible
   observables and parameter spaces, and produces a table of choices and
   results across runs.
2. Add a configuration layer for source readers and preparation functions so
   a local-input workflow can be assembled without editing a central runner.
3. Adapt the CAMELS/SPARC example to the shared composition and run-record
   conventions while keeping its domain-specific preparation explicit.
4. Demonstrate replacement of a source/preparation component and an inference
   backend in a second small example. Add a reusable backend interface only
   when the examples show the concrete common needs.
5. Add optional caching, resume behavior, parallel execution, and remote job
   support only when a real workflow requires them.

## Out of scope for the immediate milestone

- Validating the scientific accuracy of the example observable or estimator.
- Completing a Globus transfer or requiring external credentials.
- Replacing existing source-specific readers and preparation logic.
- Building a general DAG scheduler, plugin registry, or distributed runner.
- Requiring optional astronomy or inference packages for the synthetic example.
