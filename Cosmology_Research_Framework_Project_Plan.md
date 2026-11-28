# Cosmology Research Framework

**Document type:** Living project vision and implementation plan\
**Status:** Milestone 0 software survey complete; synthetic scaffold and first compact real-data workflow implemented\
**Last updated:** 2026-11-29

------------------------------------------------------------------------

## 1. Project vision

Build a modular, extensible Python framework for conducting cosmological
research. The framework should connect observational data, scientific
hypotheses and theoretical models, forward modelling and simulations,
mock observations, statistical analysis, inference, model evaluation,
and experimental design.

The long-term goal is to support three complementary capabilities:

1.  **End-to-end research platform:** Researchers can define a
    scientific investigation, configure and execute workflows, compare
    results, and preserve the complete research record.
2.  **Research workflow framework:** Researchers can assemble, replace,
    and extend scientific components to create workflows suited to
    different questions and methodologies.
3.  **Cosmology research toolbox:** The framework provides or integrates
    reusable tools for data access, simulation analysis, forward
    modelling, statistics, inference, model validation, and experimental
    design.

The initial development priority is the end-to-end research platform.
The architecture should make the other two capabilities possible without
trying to implement everything at the outset.

### Core idea

The framework should be **observation-centred but not
workflow-prescriptive**.

Observations are the empirical starting point for the main scientific
workflow. Theories and models attempt to explain observations;
simulations, analytical calculations, numerical solvers, and emulators
can help produce predictions; mock observations make predictions
comparable to measurements; inference and model evaluation assess how
well models explain the data.

However, users must also be able to start from a simulation dataset or a
newly proposed theory. The framework should provide reusable components
and interfaces rather than enforce one universal sequence.

------------------------------------------------------------------------

## 2. Scientific workflow vision

A representative end-to-end research loop is:

``` text
REAL OBSERVATIONS
       |
       v
OBSERVATIONAL DATA
       |
       v
SCIENTIFIC QUESTION
       |
       v
HYPOTHESIS / THEORY
       |
       v
THEORETICAL MODEL
       |
       v
FORWARD MODEL
       |
       +-------------------------------+
       |                               |
       v                               v
ANALYTICAL / NUMERICAL             SIMULATION /
PREDICTIONS                       EMULATOR
       |                               |
       +---------------+---------------+
                       |
                       v
                MOCK OBSERVATIONS
                       |
                       v
          COMPARISON WITH REAL DATA
                       |
                       v
                   INFERENCE
                       |
             +---------+---------+
             |         |         |
             v         v         v
          Parameter  Joint     Model
          inference  inference comparison
             |         |         |
             +---------+---------+
                       |
                       v
                MODEL EVALUATION
                       |
                       v
               INFORMATION ANALYSIS
                       |
                       v
               EXPERIMENTAL DESIGN
                       |
                       v
                NEW OBSERVATIONS
                       |
                       +----> LOOP
```

This is a conceptual map, not a mandatory execution order. Not every
investigation needs every stage. For example, simulations are optional
when analytical or numerical predictions are sufficient.

### Important scientific distinctions

Keep the following concepts separate:

-   **Observation:** Empirical measurements of the universe.
-   **Scientific question:** The problem being investigated.
-   **Hypothesis/theory:** A proposed explanation.
-   **Model:** A mathematical or computational representation of a
    hypothesis.
-   **Forward model:** A procedure that maps model parameters and
    conditions to predictions.
-   **Prediction:** The model output in a form that can be compared with
    data.
-   **Mock observation:** A prediction transformed into an
    observationally comparable representation, potentially including
    survey, instrument, selection, and noise effects.
-   **Inference:** Estimation of unknown parameters or latent
    quantities, and/or comparison of models.
-   **Model evaluation:** Assessment of fit, predictive adequacy,
    robustness, and explanatory performance.
-   **Experimental design:** Selection or optimization of future
    observations.

A hypothesis may have multiple model implementations. A model may have
multiple prediction methods. A prediction may require one or more
transformations before it is comparable with an actual observation.

------------------------------------------------------------------------

## 3. Guiding design principles

1.  **Modularity:** Scientific components should be independently
    replaceable.
2.  **Methodological agnosticism:** Do not make one simulation source,
    summary statistic, likelihood, or inference algorithm mandatory.
3.  **Extensibility:** Researchers must be able to add their own
    components without modifying the framework core.
4.  **Reuse existing software first:** Prefer established scientific
    packages. Implement new algorithms only when needed, when existing
    options do not meet requirements, or when a small foundational
    implementation is justified.
5.  **Incremental implementation:** Build one working end-to-end
    pipeline before expanding the number of features and alternatives.
6.  **Methodological discoverability:** Offer a small number of
    alternatives initially (typically two or three for important
    choices), explain their roles, and document other possible
    approaches for later. The framework should make users aware that
    methodological choices exist; it should not attempt to include every
    method.
7.  **Reproducibility and provenance:** Preserve the data,
    configurations, component versions, assumptions, execution details,
    and results needed to understand and reproduce an analysis.
8.  **Scientific transparency:** Keep scientific concepts and
    assumptions visible rather than hiding them behind opaque software
    abstractions.
9.  **Practical usability:** Start with a Python API, since Python is
    familiar to many researchers. Avoid an unnecessarily large or
    complicated core.
10. **Backend flexibility:** Components may wrap Python packages,
    external executables, or software written in other languages. The
    framework should not require every scientific computation to be
    implemented in Python.

------------------------------------------------------------------------

## 4. Initial application and first working pipeline

### Chosen starting direction

Start with **parameter inference for individual cosmological models,
followed by model comparison using real observational data**.

This is the initial demonstration application, not a limitation on the
framework's eventual scope.

A representative first workflow:

``` text
Observational dataset(s)
          |
          v
Data loading and preparation
          |
          +----------------------+
          |                      |
          v                      v
       Model A                Model B
          |                      |
          v                      v
    Forward predictions    Forward predictions
          |                      |
          v                      v
      Likelihood A           Likelihood B
          |                      |
          v                      v
  Parameter inference    Parameter inference
          |                      |
          +----------+-----------+
                     |
                     v
             Model evaluation
                     |
                     v
              Model comparison
                     |
                     v
          Results and research record
```

The first application should exercise the framework's central
capabilities while remaining scientifically manageable.

### Initial capability targets

  -----------------------------------------------------------------------
  Capability                          Initial target
  ----------------------------------- -----------------------------------
  Observational data                  Load at least one public dataset
                                      and support user-provided data

  Data preparation                    Basic validation, selection,
                                      filtering, and transformations

  Theoretical models                  At least two models suitable for
                                      the chosen research question

  Forward modelling                   Generate predictions from model
                                      parameters

  Likelihoods                         Start with a small number of
                                      established likelihood approaches

  Parameter inference                 Integrate at least two inference
                                      techniques

  Model evaluation                    Include appropriate fit and
                                      posterior predictive diagnostics

  Model comparison                    Include a defensible
                                      model-comparison method where the
                                      data and models permit it

  Reproducibility                     Save configurations, data
                                      references, software/component
                                      versions, and results

  Research management                 Create, save, reopen, extend, and
                                      rerun a research experiment
  -----------------------------------------------------------------------

The exact observational dataset, cosmological models, likelihoods,
inference packages, and comparison methods remain to be selected after
reviewing existing software and scientific suitability.

### Important qualification

Do not assume every model-comparison method is interchangeable. For
example, Bayesian evidence requires appropriate prior specification and
evidence-capable inference. Goodness-of-fit, posterior predictive
checks, information criteria, and Bayesian evidence answer different
questions. Select methods based on the scientific task and document
their assumptions.

------------------------------------------------------------------------

## 5. Research experiments and computational workflows

Treat **Research Experiment** and **Workflow** as separate concepts.

### Research Experiment

A persistent record of the scientific investigation. It may contain:

-   Research question and motivation
-   Hypotheses and scientific assumptions
-   Observational datasets and data references
-   Models and model parameters
-   Likelihood and inference choices
-   One or more computational workflows
-   Configurations and software versions
-   Execution history
-   Results, diagnostics, and comparisons
-   Notes and scientific conclusions

A research experiment should be reopenable, modifiable, extendable, and
rerunnable.

### Workflow

A computational procedure that connects components and defines execution
dependencies.

A single research experiment may contain multiple workflows. For
example, the same question could be investigated using different
likelihoods, inference algorithms, datasets, or summary statistics.

This distinction supports methodological robustness studies and
comparisons of analysis choices without duplicating the scientific
investigation itself.

------------------------------------------------------------------------

## 6. Provisional architectural areas

The following are conceptual areas, not a finalized package layout.

  -----------------------------------------------------------------------
  Area                                Responsibilities
  ----------------------------------- -----------------------------------
  **Core**                            Small set of component interfaces,
                                      data contracts, validation,
                                      registration/discovery mechanisms

  **Data**                            Observational data, simulation
                                      data, mock observations, loading,
                                      access, validation, metadata

  **Models**                          Hypotheses/model representations,
                                      parameters, theoretical models,
                                      forward models, emulators

  **Analysis**                        Summary statistics, covariance
                                      estimation, transformations,
                                      simulation analysis

  **Statistics**                      Likelihoods, information analysis,
                                      diagnostics and related statistical
                                      methods

  **Inference**                       Parameter inference, joint
                                      inference, model comparison

  **Experimental Design**             Information-based analysis and
                                      planning of future observations

  **Workflows**                       Connecting components, dependency
                                      management, execution

  **Research**                        Persistent experiments,
                                      configurations, results, provenance
  -----------------------------------------------------------------------

### Core should remain small

Avoid building a large abstraction layer that users must understand
before doing useful research. Introduce interfaces when they enable
genuine interchangeability, validation, or reuse. Do not abstract every
function merely for architectural symmetry.

### Component interoperability

Components should communicate through explicit, documented data
contracts. We need to determine suitable representations for common
scientific objects, such as:

-   Observational datasets and uncertainties
-   Model parameters and priors
-   Predictions and derived observables
-   Covariance matrices
-   Likelihood definitions and evaluations
-   Posterior samples and diagnostics
-   Model-comparison results
-   Provenance and metadata

The data contracts should be flexible enough for different probes and
statistical methods without collapsing everything into an overly
generic, untyped object.

------------------------------------------------------------------------

## 7. Planned flexibility and future options

The framework should eventually accommodate the following choices. These
are roadmap items, not commitments to implement every option.

  -----------------------------------------------------------------------
  Category                Initial direction       Future options to
                                                  investigate
  ----------------------- ----------------------- -----------------------
  Simulation sources      A limited initial       Quijote, CAMELS,
                          source and custom-data  IllustrisTNG,
                          support                 AbacusSummit, other
                                                  simulation suites

  Simulation software     Adapter/integration     GADGET, RAMSES, SWIFT,
                          approach                other external codes

  Forward models          A small number of       CLASS, CAMB,
                          established options     analytical/numerical
                          plus custom models      solvers, emulators,
                                                  differentiable models

  Simulation analysis     A small number of       Power spectrum,
                          useful summary          correlation function,
                          statistics              bispectrum, density
                                                  fields, Minkowski
                                                  functionals,
                                                  field-level methods

  Mock observations       Start with one          Modular transformations
                          manageable              for survey geometry,
                          observation-model       selection effects,
                          approach                instrument response,
                                                  noise, masks,
                                                  calibration; complete
                                                  observation-model
                                                  components

  Observational sources   One initial public      CMB, supernovae Ia,
                          dataset plus            BAO, galaxy surveys,
                          user-provided data      weak lensing, other
                                                  probes and surveys

  Likelihoods             Two or more suitable    Gaussian, multivariate
                          established options     Gaussian, Student-t,
                                                  simulation-based and
                                                  other likelihood
                                                  approaches

  Inference               Two techniques          MCMC, nested sampling,
                          initially               simulation-based
                                                  inference, variational
                                                  methods, other samplers

  Joint inference         Preserve architectural  Multi-probe,
                          support; implement      multi-survey,
                          incrementally           shared-parameter and
                                                  hierarchical inference

  Model evaluation        Basic diagnostics and   Posterior predictive
                          appropriate comparison  checks,
                                                  goodness-of-fit,
                                                  Bayesian evidence,
                                                  information criteria,
                                                  robustness tests

  Information analysis    One initial approach    Fisher information,
                                                  mutual information,
                                                  expected information
                                                  gain, sensitivity
                                                  analysis

  Experimental design     Basic                   Expected utility,
                          information-guided      optimal design,
                          planning                adaptive design, survey
                                                  optimization, active
                                                  learning

  Workflow interface      Python API              Configuration-driven
                                                  workflows, workflow
                                                  visualization,
                                                  command-line interface

  Execution               Local execution         Parallel, distributed,
                          initially               and high-performance
                                                  execution
  -----------------------------------------------------------------------

### Mock-observation architecture decision

Eventually support both:

1.  A complete observation-model component that handles the full
    transformation from theoretical prediction to observable.
2.  Independently composable transformations, such as survey window,
    instrument response, selection function, and noise.

Start with whichever approach best supports the first working
application. Keep the alternative documented for later.

### Experimental-design development

Develop incrementally:

1.  Basic information analysis and sensitivity.
2.  Comparison of hypothetical observational configurations.
3.  More advanced experimental design and integration with real
    observational planning.

------------------------------------------------------------------------

## 8. Existing software and integration strategy

Before implementing core functionality, survey existing scientific
packages and frameworks.

The goal is to reuse and integrate established tools rather than
duplicate them.

Initial projects to investigate:

  ----------------------------------------------------------------------------------
  Project                                        Why investigate it
  ---------------------------------------------- -----------------------------------
  [Cobaya](https://cobaya.readthedocs.io/)       Cosmological parameter inference,
                                                 likelihoods, theory-code
                                                 integration

  [CosmoSIS](https://cosmosis.readthedocs.io/)   Modular cosmological analysis
                                                 pipelines and component interfaces

  [CLASS](https://class-code.net/)               Cosmological theoretical
                                                 predictions

  [CAMB](https://camb.readthedocs.io/)           Cosmological calculations and
                                                 predictions

  [NaMaster](https://namaster.readthedocs.io/)   Cosmological power-spectrum
                                                 estimation

  [NumPyro](https://num.pyro.ai/)                Probabilistic modelling and
                                                 inference
  ----------------------------------------------------------------------------------

This list is a starting point, not a final dependency list.

For each relevant project, investigate:

-   Scientific capabilities and supported methods
-   Component and plugin architecture
-   Data representations and interfaces
-   Configuration and workflow management
-   Custom extension mechanisms
-   Provenance and reproducibility
-   Strengths, limitations, and integration possibilities
-   Whether functionality should be reused directly, wrapped, or left to
    the user

Do not assume that every package needs a framework-specific adapter.
Integrate only where it provides meaningful interoperability or
usability.

------------------------------------------------------------------------

## 9. Implementation plan

The following is a provisional milestone sequence. Adjust it as
architectural research reveals what can be reused.

### Milestone 0 --- Requirements and architectural research

-   [ ] Consolidate project requirements.
-   [ ] Survey Cobaya and CosmoSIS.
-   [ ] Examine relevant data, model, inference, and statistical
    packages.
-   [ ] Identify reusable capabilities and architectural gaps.
-   [ ] Define initial scientific use case and datasets.
-   [ ] Decide the minimum component interfaces and data contracts.
-   [ ] Define the research-experiment and workflow concepts.
-   [ ] Establish the first implementation scope.

**Exit criterion:** A practical architecture and dependency strategy
that can support the first complete application without unnecessary
abstractions.

### Milestone 1 --- Minimal end-to-end research application

-   [ ] Create and persist a research experiment.
-   [ ] Load and validate observational data.
-   [ ] Register at least two suitable theoretical models.
-   [ ] Generate model predictions.
-   [ ] Connect suitable likelihood implementations.
-   [ ] Integrate at least two inference techniques.
-   [ ] Run parameter inference for individual models.
-   [ ] Perform model evaluation and comparison.
-   [ ] Save configurations, results, and provenance.
-   [ ] Demonstrate reopening and rerunning an experiment.

**Exit criterion:** A researcher can execute a complete, reproducible
model-comparison investigation through the Python API.

### Milestone 2 --- Strengthen the framework

-   [ ] Improve component registration and discovery.
-   [ ] Improve validation and error reporting.
-   [ ] Support custom researcher-defined components.
-   [ ] Improve data and prediction interoperability.
-   [ ] Support multiple workflows within a research experiment.
-   [ ] Add additional datasets and methodological alternatives.
-   [ ] Add joint-inference functionality.

**Exit criterion:** Researchers can assemble and modify workflows
without changing the framework's core.

### Milestone 3 --- Simulation and mock-observation workflows

-   [ ] Integrate public simulation datasets.
-   [ ] Provide dataset-specific loading/access adapters where useful.
-   [ ] Integrate simulation-analysis tools.
-   [ ] Support additional summary statistics.
-   [ ] Implement or integrate mock-observation generation.
-   [ ] Support comparison between simulation-derived predictions and
    real observations.

**Exit criterion:** Simulation-driven and observation-driven workflows
can share the same underlying infrastructure.

### Milestone 4 --- Research toolbox and experimental design

-   [ ] Expand information-analysis methods.
-   [ ] Add sensitivity and uncertainty-analysis tools.
-   [ ] Support comparison of hypothetical experimental configurations.
-   [ ] Expand model-validation capabilities.
-   [ ] Integrate additional forward models and emulators.
-   [ ] Investigate advanced experimental-design methods.

**Exit criterion:** The framework supports a broader research cycle,
including the planning of future observations.

### Milestone 5 --- Broader research platform

Potential longer-term work:

-   [ ] Configuration-driven workflows.
-   [ ] Workflow visualization.
-   [ ] Parallel and distributed execution.
-   [ ] More comprehensive experiment tracking.
-   [ ] Additional cosmological probes and simulation ecosystems.
-   [ ] Advanced model discovery and comparison workflows.

------------------------------------------------------------------------

## 10. Current decisions

These are the decisions established so far.

  -----------------------------------------------------------------------
  Topic                               Decision
  ----------------------------------- -----------------------------------
  Overall objective                   Modular, extensible cosmology
                                      research framework

  Long-term capabilities              End-to-end platform, workflow
                                      framework, research toolbox

  First development priority          End-to-end research platform

  Scientific orientation              Observation-centred, but not
                                      restricted to observation-first
                                      execution

  First application                   Parameter inference followed by
                                      model comparison

  Component design                    Independently replaceable and
                                      extensible

  Method selection                    Start with approximately 2--3
                                      choices for important components

  Additional methods                  Document as future options

  Existing software                   Prefer established packages; build
                                      only what is needed

  Custom implementations              Researchers should be able to add
                                      their own

  Research experiments                Persistent, reopenable, extendable,
                                      and rerunnable

  Workflow representation             Separate scientific experiment from
                                      computational workflow

  Primary interface                   Python API

  Configuration-driven interface      Potential future addition

  Mock observations                   Eventually support both complete
                                      and composable observation models

  Experimental design                 Develop incrementally

  Development approach                Establish the big picture and a
                                      working pipeline before expanding
                                      individual stages
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 11. Open questions

These are not settled yet and should be addressed during architectural
research.

1.  What should the minimum common data contracts be?
2.  How should theoretical models, forward models, and prediction
    components be represented?
3.  How should component registration and discovery work?
4.  How should the framework represent parameter spaces, priors, and
    shared parameters?
5.  How should observational datasets represent uncertainties,
    covariance, masks, and metadata?
6.  How should workflows execute, manage dependencies, and handle
    failures?
7.  How should experiments and results be stored on disk?
8.  What provenance information is necessary for reproducibility?
9.  Which existing packages should be integrated directly, and which
    need adapters?
10. What is the simplest scientifically defensible first
    model-comparison application?

------------------------------------------------------------------------

## 12. Development discipline

To keep the project focused:

-   Maintain this document as the living record of the project vision,
    decisions, implementation plan, and roadmap.
-   Maintain `cosmology_workflow/PROJECT_GUIDE.md` as the package-level guide
    to structure, logic flow, reuse, and extension; update it when those change.
-   Update it when a significant architectural or scientific decision is
    made.
-   Distinguish settled decisions from provisional proposals and open
    questions.
-   Do not silently turn future possibilities into immediate
    implementation requirements.
-   Do not add dependencies without understanding what capability they
    provide.
-   Validate the complete end-to-end workflow before substantially
    expanding individual components.
-   Keep scientific assumptions and methodological limitations
    documented.
-   Prefer small, testable milestones with explicit exit criteria.

**Immediate next action:** Select one CAMELS catalog product and one
SPARC-derived observable, define a common summary-table schema and
uncertainty treatment, then implement the source adapters without fetching
full simulation or observation releases.

------------------------------------------------------------------------

## 13. Architectural survey findings (2026-11-29)

### Recommendation

Provisionally use **Cobaya** as the first cosmology and inference backend. Build a thin research-experiment and provenance layer around it; reuse Cobaya for theory/likelihood components, parameter/prior handling, sampling, resolved configurations, output, and component citations. Do not build a replacement sampler or general workflow engine before a concrete need is demonstrated.

Treat **CosmoSIS** as an architectural reference and possible later backend. Its ordered modules and shared DataBlock are useful for inspectable, sequential, cross-language pipelines. It overlaps with Cobaya on inference, theory codes, likelihoods, and configuration, so do not integrate both in the first working application.

### Supporting software

- **Astropy Table:** use for tabular measurements with units and metadata, alongside explicit contracts for observable identity, uncertainty/covariance, data source, and provenance.
- **SACC:** use when the selected data fit its cosmological summary-statistic, tracer, and covariance model; it is not a universal observation container.
- **ArviZ:** evaluate as a result interchange target for posterior samples, diagnostics, observed data, and predictive checks. Confirm Cobaya sampler compatibility before treating it as a project-wide format.
- **Inference methods:** Cobaya provides MCMC and an optional PolyChord interface. Evaluate a nested-sampling method for model evidence, but document that evidence depends on appropriate normalized priors. Compare PolyChord installation and integration against a dynesty adapter before selecting.

### Provisional architecture direction

1. A persistent research experiment holds the question, models/hypotheses, dataset references, assumptions/priors, multiple named workflows or runs, results, diagnostics, and scientific notes.
2. A small Cobaya backend adapter translates explicit experiment settings, runs the analysis, and captures the resolved config, native products, package/component versions, and citations.
3. Dataset references record source/release, citation/license, checksum when feasible, observable/units, preparation steps, uncertainties, and covariance.
4. Preserve native backend results; add ArviZ conversion only after a prototype confirms useful interoperability.
5. Let researchers provide Cobaya theory and likelihood components. Add other backend adapters only when they enable a demonstrated use case. A general plugin registry or workflow DAG is not part of the initial scope.

### Current folder snapshot

At this stage, three root-level Python files were kept as import-safe
references for source and inference components. The current reusable
implementation is organized under `cosmology_workflow/`; those early root
prototypes are not part of the core package layout.

### Decisions still open

- First observational dataset/probe and release, including data and likelihood suitability.
- Baseline cosmology and comparison model.
- Likelihood and nuisance-parameter treatment.
- Two initial inference techniques and nested-sampler dependency choice.
- Model-comparison method (evidence, predictive performance, or explicitly distinct diagnostics) and its assumptions.
- Minimum experiment manifest and provenance fields.
- Whether ArviZ integration is practical for selected Cobaya samplers.

A public Type Ia supernova likelihood supported by Cobaya is a candidate for evaluation, not a selected dataset. Scientific suitability, covariance/systematics treatment, model choice, priors, and the intended comparison question must be reviewed first.

### Survey sources

- [Cobaya overview](https://cobaya.readthedocs.io/en/stable/)
- [Cobaya theory dependencies](https://cobaya.readthedocs.io/en/latest/theories_and_dependencies.html)
- [Cobaya samplers](https://cobaya.readthedocs.io/en/latest/sampler.html)
- [Cobaya supernova likelihoods](https://cobaya.readthedocs.io/en/latest/likelihood_sn.html)
- [Cobaya output and run resuming](https://cobaya.readthedocs.io/en/latest/output.html)
- [CosmoSIS concepts and DataBlock](https://cosmosis.readthedocs.io/en/latest/intro/overview.html)
- [CosmoSIS standard library](https://cosmosis.readthedocs.io/en/latest/usage/standard_library_overview.html)
- [Astropy Table](https://docs.astropy.org/en/stable/table/)
- [SACC data model](https://sacc.readthedocs.io/en/stable/intro.html)
- [ArviZ InferenceData schema](https://python.arviz.org/en/stable/schema/schema.html)
- [emcee diagnostics](https://emcee.readthedocs.io/en/v3.1.2/tutorials/autocorr/)
- [dynesty documentation](https://dynesty.readthedocs.io/en/latest/)

This survey was based on documentation review; package compatibility, versions, and runtime behavior still need to be checked in the selected environment.

------------------------------------------------------------------------

## 14. Approved first application and initial implementation (2026-11-29)

The first demonstration is an integrated simulation-to-observation workflow
using CAMELS simulation products and SPARC observations, with two validation
stages:

1. **Simulation recovery:** Hold out known CAMELS runs from forward-model
   training, treat their outputs as pseudo-observations, and check whether
   inference recovers their known input parameters.
2. **Real-observation fit:** Apply the validated path to a selected SPARC
   sample and observable. Treat this initially as a workflow demonstration
   or consistency check, not as a claim of independent predictive success.

The first observable and matching/selection rules are not yet finalized.
The implementation must not assume that a published scaling relation is
independent of simulation calibration. Calibration overlap and the limitations
of the SPARC sample must be recorded with any scientific result.

Initial source review supports using compact products rather than snapshots:
CAMELS distributes halo/subhalo catalogs, parameter files, and summary
statistics separately from raw simulation outputs. The SPARC site publishes
compact galaxy and mass-model tables alongside larger profile archives. A
published CAMELS–SPARC analysis selected 152 galaxies from the 175-galaxy
SPARC sample after documented inclination and rotation-curve-coverage cuts.
It compared stellar size, central dark-matter fraction, central dark-matter
mass, and total mass against stellar mass. Its authors state that the dark
matter correlations were not calibration targets for the reference models;
these are promising candidates for reducing circularity, subject to checking
the exact simulation suite, catalog definitions, and measurement covariance.
SPARC is not statistically complete or volume limited, so the first result
must be framed as a controlled workflow demonstration.

### Data and resource constraints

- Do not download full CAMELS or SPARC datasets. Storage is limited.
- Work from compact catalogs or precomputed summary tables where possible;
  do not load particle snapshots for the first workflow unless a later
  decision demonstrates they are necessary.
- Use generated, small data for software smoke checks. Clearly label it as
  synthetic and do not present it as scientific validation.
- Keep source-specific data acquisition separate from normalized data
  contracts so users can select local files, Globus transfers, or other
  providers without changing inference code.
- Treat reusable data acquisition as a future package layer, separate from
  format readers and scientific preparation. Providers may implement direct
  HTTPS, Globus, archive APIs, or local-file staging; they should preflight
  size and metadata, respect storage limits, and record retrieval provenance.
  Downloads and authentication must be invoked explicitly, never on import.

### Initial package structure and scope

The first dependency-light scaffold provides explicit measurement and
simulation-summary contracts, generic CSV readers, a deterministic holdout
split, a simple replaceable interpolator, and a small Gaussian grid posterior.
These components establish interfaces and enable a tiny generated example;
they are not yet a validated CAMELS emulator or production inference system.
Early root-level source and inference prototypes were retained locally during
development. The reusable implementation is now organized in
`cosmology_workflow/`; the core package does not depend on those prototypes.

Cobaya remains the provisional production inference backend based on the
survey, but the current environment does not have Cobaya or the scientific
Python stack installed. The built-in grid method is limited to smoke-scale
examples. A Cobaya adapter, specialized CAMELS/SPARC source readers, and a
scientifically defensible covariance/likelihood should follow only after the
selected simulation products, SPARC release, and shared observable contract
are established.

Source references:

- [CAMELS data organization](https://camels.readthedocs.io/en/latest/organization.html)
- [CAMELS overview](https://camels.readthedocs.io/en/latest/description.html)
- [SPARC data products](https://astroweb.cwru.edu/SPARC/)
- [CASCO I: CAMELS–SPARC sample, observables, and calibration discussion](https://academic.oup.com/mnras/article/525/4/6191/7261738)

------------------------------------------------------------------------

## 15. Approved real-data implementation plan

The user approved this implementation plan on 2026-11-29. Implementation and
data preparation are now complete; current measurements, code, and limitations
are summarized in Section 16.

### Scientific target

- Use one CAMELS suite initially: IllustrisTNG, first-generation
  `L25n256`, at the `z=0` catalog snapshot.
- Infer the single astrophysical parameter `A_SN1`, fixing the other
  parameters to their fiducial values for this first demonstration.
- Compare the binned relation between total stellar mass and dark matter
  mass inside the stellar half-mass radius, `M_DM(<R*,1/2)` versus `M*`.
  The CAMELS SUBFIND catalog exposes these quantities directly through
  `SubhaloMassInHalfRadType` (dark matter component) and
  `SubhaloMassType` (total stellar component); no particle snapshots should
  be required.
- Use the 1P `A_SN1` sweep: its four varied values plus the fiducial run.
  First perform a metadata-only listing to confirm the current run names,
  parameter values, file paths, and sizes. Hold out one interior parameter
  run for simulation recovery; train on the remaining runs.
- For SPARC, start from the official compact `Table1.mrt` galaxy table and
  `Table2.mrt` rotation-curve/mass-model table. Reproduce the published
  SPARC selection (including inclination and rotation-curve coverage cuts)
  and the published conversion from projected effective radius to a
  comparable 3D stellar half-mass radius. Derive the observed central dark
  matter mass using a documented baryonic mass-to-light assumption and
  uncertainty propagation. Keep the assumptions in the experiment record.

This observable has a direct catalog mapping and published CAMELS–SPARC
precedent. The reference study used 152 selected SPARC galaxies and reports
that its dark-matter relations were not calibration targets for the reference
models. That reduces one circularity concern but does not establish an
independent prediction; the first real-data result remains a workflow
demonstration.

### Data transfer and storage budget

1. List only the five candidate IllustrisTNG `groups_090.hdf5` catalog files
   and the matching parameter metadata using Globus metadata operations.
   Do not transfer or open simulation payloads in this preflight.
2. Transfer only those five catalogs and the two SPARC text tables. Never
   transfer snapshots, all CAMELS runs, all redshifts, or full profile
   archives for this milestone.
3. Target a **500 MB maximum for the combined real-data files**. If the
   metadata listing exceeds that budget, use the CAMELS hosted environment
   to extract the required catalog columns and export a compact summary
   table, or return with the measured size for a revised plan. Do not exceed
   the cap silently.
4. Preserve raw downloaded files only as needed for provenance; the reusable
   analysis inputs should be compact derived tables. Record source release,
   paths, file sizes/checksums, parameter values, selections, units, and
   transformations.

### Inference and validation

- Replace the synthetic inverse-distance emulator with a one-parameter
  interpolator over the real simulation-derived binned summaries. Validate
  its held-out prediction before using it with SPARC.
- Use a Cobaya custom likelihood and MCMC for the real parameter fit. The
  likelihood should compare the common binned summaries and include an
  explicit uncertainty model; the current diagonal-only measurement
  contract is insufficient if bootstrap estimates show important
  cross-bin covariance.
- Treat the recovery posterior as a pipeline validation, not evidence that
  CAMELS parameters are measured accurately from five runs. Report the
  held-out run, posterior coverage/recovery error, interpolation error,
  priors, and limitations.
- Defer model comparison, multiple simulation suites, and additional
  observables until this one-parameter fit is reproducible.

### Environment and package setup

- Keep the system Python untouched. Create an isolated `.venv` for the
  project; the current interpreter is Python 3.14 and has no `pip` module.
  Check whether `ensurepip` is available, and verify wheel compatibility
  before installing.
- Proposed runtime packages: **NumPy, SciPy, h5py, and Cobaya**. Add
  **Astropy** only if its table/unit support materially simplifies the
  SPARC reader. Add a Globus client only if the approved transfer method
  requires it. Do not add pandas, plotting packages, or optional Cobaya
  theory codes for this first fit.
- Keep package files separate from data files and target a total working
  footprint below **1 GB**, including the environment and selected data.
  If compatible wheels are unavailable for Python 3.14, stop before a
  source build and propose a supported local Python version/environment.

### Proposed execution order after approval

1. Create the isolated environment and install only approved dependencies.
2. Confirm the Globus inventory and exact byte counts against the transfer
   cap; then retrieve the selected small files.
3. Inspect catalog shapes, units, and run parameters; build and validate the
   compact CAMELS summary table and SPARC derived table.
4. Implement the matching selection, binned statistic, uncertainty model,
   held-out recovery, Cobaya likelihood, and SPARC fit.
5. Save an experiment manifest and report the data provenance, package
   versions, posterior, diagnostics, recovery check, and limitations.

### Approval boundary

The 500 MB real-data cap and 1 GB combined working-footprint cap remain active.
Any need to exceed either cap, build scientific packages from source, or use a
different observable or dataset requires a revised proposal first.

------------------------------------------------------------------------

## 16. First compact real-data implementation (2026-11-29)

### Installed environment and storage

- Created `.venv` with Python 3.14.4. All scientific packages installed as
  compatible wheels; no source builds were used.
- The package core has no mandatory third-party dependencies. The optional
  `real-data` extra includes NumPy 2.5.5, SciPy 1.18.1, h5py 3.16.0, Astropy
  8.0.3, and Cobaya 3.6.2 for this workflow. The full resolved demonstration
  environment is pinned in `requirements.lock`.
- Cobaya's resolver installed pandas 3.1.1, Matplotlib 3.11.2, GetDist 1.7.7,
  and other support packages transitively. The user approved retaining these
  transitive dependencies; they are not direct project dependencies.
- `.venv` uses 538 MB and `data/raw/` uses 83 MB (about 621 MB combined), below
  the 1 GB working cap. The selected raw CAMELS catalogs total 86,065,920
  bytes; the SPARC tables and metadata add under 0.4 MB. No snapshots or full
  profile archives were downloaded.
- Globus credentials/client were not available in this environment. After
  metadata-only file-size confirmation, the selected CAMELS catalog files
  were retrieved over the public Flatiron HTTPS mirror. SPARC tables came from
  the official SPARC data site. File sizes and SHA256 values are recorded in
  `data/processed/data_manifest.json`.

### Data preparation and estimator

- CAMELS files are the five first-generation IllustrisTNG `1P` `groups_090`
  catalogs at z=0, `A_SN1 = [0.25, 0.5, 1, 2, 4]`. Catalog fields are converted
  from `10^10 Msun/h` and `ckpc/h` to `Msun` and physical kpc.
- CAMELS selection applies the CASCO cuts: stellar half-mass radius greater
  than the z=0 TNG minimum softening, estimated star count within the stellar
  half-mass radius greater than 50, positive central DM mass, and
  `log10(sSFR/yr^-1) > -10.5`.
- SPARC parsing reads the official Table 1 and Table 2 products. The first
  derived table has 90 galaxies after `inclination > 30 deg`, curve coverage
  of `Reff`, target-radius coverage to `1.35 Reff`, and positive rotation-curve
  DM residual. The extra target-radius requirement is stricter than the
  published 152-galaxy selection because extrapolation is disallowed here.
- SPARC `M* = 0.6 L[3.6]` (Table 1 luminosity is in `10^9 Lsun`). The dark-matter
  estimate is a spherical-equivalent residual from observed, gas, disk, and
  bulge component velocities evaluated at `1.35 Reff`; disk and bulge
  contributions are rescaled from reference mass-to-light ratios 0.5 and 0.7
  to 0.6. Velocity measurement error is propagated for the per-galaxy table.
- Both samples use 0.5 dex stellar-mass bins and report median `log10 M_DM`.
  Only three bins are populated in all five simulation runs and SPARC. For
  inference, SPARC median sampling errors are combined with a fully correlated
  0.10 dex systematic floor to form the covariance matrix.

### Inference and checks

- Added source readers at `cosmology_workflow/data/camels_subfind.py` and
  `cosmology_workflow/data/sparc.py`, a compact-table builder at
  `cosmology_workflow/workflows/real_data.py`, and a Cobaya likelihood at
  `cosmology_workflow/inference/cobaya_sparc.py`.
- The holdout run is `A_SN1=0.5`; the remaining four runs define a piecewise
  linear predictor. With `Rminus1_stop=0.01`, the chain stopped after 800
  accepted samples. Its posterior mean was 1.00 and its 16–84% interval was
  `[0.467, 1.482]`, which contains the truth but is broad and has a substantial
  mean offset. This is a limited recovery check, not evidence of precise
  interpolation.
- A real SPARC run uses the same covariance-aware Gaussian likelihood and a
  uniform prior over `[0.25, 4]`. It converged after 1,280 accepted samples;
  posterior mean was 0.457 and the 16–84% interval was `[0.305, 0.597]`. This
  is a workflow output, not an independent astrophysical constraint. Native
  Cobaya chains and machine-readable summaries are saved under ignored
  `runs/camels_sparc/` paths.
- The builder, byte-level checksums, Python compilation, synthetic example,
  likelihood evaluation, and both Cobaya workflows have completed. The raw
  source files are ignored by version control; the compact CSVs and provenance
  manifest are local workflow inputs.

### Limitations and interpretation

- This is a workflow demonstration; the SPARC sample is not complete or
  volume-limited, and the current SPARC observable is an approximate
  spherical-equivalent rotation-curve residual rather than a full dynamical
  mass decomposition.
- The SPARC radius coverage differs from the published selection and leaves
  90 rather than 152 objects. The common likelihood has only three bins.
- The observational covariance is a pragmatic first model. The shared 0.10 dex
  systematic floor is an explicit assumption; correlated distance effects,
  detailed mass-to-light uncertainty, CAMELS finite-volume covariance, and
  emulator discrepancy are not yet fully modeled.
- One held-out parameter run validates only interpolation/recovery for this
  compact five-run slice. No conclusion should be drawn about a robust or
  independent astrophysical measurement of `A_SN1`.

### Next milestone

Before interpreting the SPARC posterior, compare the derived table and binned
relation against the published CASCO measurement more closely, resolve the
radius-coverage/sample mismatch, and improve the uncertainty and emulator-error
models. Preserve the current run as a reproducible baseline rather than
silently changing its observable definition.

### Future capability: data acquisition pipelines

The current files were downloaded manually over HTTPS after checking the
public listings. This is adequate for the demonstration, but it is not the
project's intended long-term acquisition model. Add a replaceable acquisition
layer that can discover and preflight source files, check transfer size and
storage constraints, stage local inputs, verify checksums, and preserve source
and retrieval provenance. Keep provider/transport adapters (for example,
HTTPS, Globus, archive APIs, and local files) separate from source-format
parsers and scientific transformations. Network access and authentication
must be invoked explicitly by a workflow, not triggered during import.
