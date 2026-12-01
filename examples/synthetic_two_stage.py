"""Run a tiny synthetic holdout-recovery and observation-fit workflow.

Run from the repository root with ``python3 -m examples.synthetic_two_stage``.
All data are generated in memory; this example does not download datasets.
Run artifacts are written beneath the path configured as ``synthetic_runs``.
"""

import argparse
from pathlib import Path

from cosmology_workflow.data import MeasurementSet, SimulationTable
from cosmology_workflow.forward import SimulationSummaryEmulator
from cosmology_workflow.workflows import (
    ComponentProvenance,
    DataSourceProvenance,
    load_path_config,
    RunProvenance,
    run_grid_analysis,
    split_simulation_runs,
)


def synthetic_simulations() -> SimulationTable:
    parameter_values = (0.0, 0.2, 0.5, 0.8, 1.0)
    return SimulationTable(
        parameter_names=("feedback_strength",),
        observable="synthetic_scaling_statistic",
        parameter_rows=tuple((value,) for value in parameter_values),
        observable_values=tuple(2.0 + 3.0 * value for value in parameter_values),
        unit="arbitrary units",
        source="generated synthetic CAMELS-like summaries",
        run_ids=tuple(f"run-{i}" for i in range(len(parameter_values))),
        metadata={"purpose": "software demonstration only"},
    )


def main(config_file: str | Path | None = None) -> None:
    paths = load_path_config(config_file)
    simulations = synthetic_simulations()
    run_root = paths.synthetic_runs
    parameter_grid = {"feedback_strength": tuple(i / 100 for i in range(101))}
    source = DataSourceProvenance(
        source_id="synthetic-example",
        dataset="generated CAMELS-like summary table",
        locator="in-memory:synthetic_simulations",
        metadata={"purpose": "software demonstration only"},
    )
    observation_source = DataSourceProvenance(
        source_id="synthetic-observation",
        dataset="generated SPARC-like summary",
        locator="in-memory:synthetic_observation",
        metadata={"purpose": "software demonstration only; not real SPARC data"},
    )

    # Stage 1: exclude a known run from emulator training, then infer its input.
    held_out = split_simulation_runs(simulations, {"run-2"})
    recovery_emulator = SimulationSummaryEmulator(held_out.training)
    truth = held_out.held_out.parameter_rows[0][0]
    pseudo_observation = MeasurementSet(
        observable=simulations.observable,
        values=held_out.held_out.observable_values,
        standard_deviations=(0.08,),
        unit=simulations.unit,
        source="held-out synthetic simulation run",
    )
    recovery = run_grid_analysis(
        pseudo_observation,
        lambda point: (recovery_emulator.predict(point),),
        parameter_grid,
        run_id="holdout-recovery",
        provenance=RunProvenance(
            data_sources=(source,),
            preparation=ComponentProvenance(
                "cosmology_workflow.workflows.holdout.split_simulation_runs",
                configuration={"held_out_run_ids": ["run-2"]},
            ),
            forward_model=ComponentProvenance(
                "cosmology_workflow.forward.SimulationSummaryEmulator",
                configuration={"training_run_ids": list(held_out.training.run_ids)},
            ),
        ),
        output_dir=run_root / "holdout-recovery",
        metadata={"stage": "known-run recovery", "held_out_run": "run-2"},
        workflow_configuration=paths.to_dict(),
    )

    # Stage 2: use all training summaries to fit a generated observation.
    observation_emulator = SimulationSummaryEmulator(simulations)
    synthetic_observation = MeasurementSet(
        observable=simulations.observable,
        values=(3.56,),
        standard_deviations=(0.12,),
        unit=simulations.unit,
        source="generated SPARC-like summary (not real SPARC data)",
    )
    observation_fit = run_grid_analysis(
        synthetic_observation,
        lambda point: (observation_emulator.predict(point),),
        parameter_grid,
        run_id="generated-observation-fit",
        provenance=RunProvenance(
            data_sources=(source, observation_source),
            preparation=ComponentProvenance(
                "examples.synthetic_two_stage.synthetic_simulations",
                configuration={"run_ids": list(simulations.run_ids)},
            ),
            forward_model=ComponentProvenance(
                "cosmology_workflow.forward.SimulationSummaryEmulator",
                configuration={"training_run_ids": list(simulations.run_ids)},
            ),
        ),
        output_dir=run_root / "generated-observation-fit",
        metadata={"stage": "generated-observation fit"},
        workflow_configuration=paths.to_dict(),
    )

    print("SYNTHETIC DEMONSTRATION ONLY")
    print(f"Holdout truth: {truth:.2f}")
    print(f"Holdout posterior mean: {recovery.posterior.mean('feedback_strength'):.2f}")
    print(f"Generated-observation posterior mean: {observation_fit.posterior.mean('feedback_strength'):.2f}")
    print(f"Run records: {recovery.record_path.parent} and {observation_fit.record_path.parent}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="TOML path configuration file")
    main(parser.parse_args().config)
