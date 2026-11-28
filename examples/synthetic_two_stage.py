"""Run a tiny synthetic holdout-recovery and observation-fit workflow.

Run from the repository root with ``python3 -m examples.synthetic_two_stage``.
All data are generated in memory; this example does not download datasets.
"""

from cosmology_workflow.data.contracts import MeasurementSet, SimulationTable
from cosmology_workflow.forward import SimulationSummaryEmulator
from cosmology_workflow.inference import run_grid_inference
from cosmology_workflow.workflows.holdout import split_simulation_runs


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


def main() -> None:
    simulations = synthetic_simulations()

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
    recovery = run_grid_inference(
        pseudo_observation,
        lambda point: (recovery_emulator.predict(point),),
        {"feedback_strength": tuple(i / 100 for i in range(101))},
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
    observation_fit = run_grid_inference(
        synthetic_observation,
        lambda point: (observation_emulator.predict(point),),
        {"feedback_strength": tuple(i / 100 for i in range(101))},
    )

    print("SYNTHETIC DEMONSTRATION ONLY")
    print(f"Holdout truth: {truth:.2f}")
    print(f"Holdout posterior mean: {recovery.mean('feedback_strength'):.2f}")
    print(f"Generated-observation posterior mean: {observation_fit.mean('feedback_strength'):.2f}")


if __name__ == "__main__":
    main()
