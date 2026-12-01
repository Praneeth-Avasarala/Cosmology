"""Deterministic simulation holdout splits for recovery validation."""

from dataclasses import dataclass

from cosmology_workflow.data.data_models import SimulationTable


@dataclass(frozen=True)
class HoldoutSplit:
    training: SimulationTable
    held_out: SimulationTable


def split_simulation_runs(table: SimulationTable, held_out_run_ids: set[str]) -> HoldoutSplit:
    """Separate named runs and guard against leakage or empty partitions."""
    known = set(table.run_ids)
    unknown = held_out_run_ids - known
    if unknown:
        raise ValueError(f"unknown held-out run ids: {', '.join(sorted(unknown))}")
    training_indices = [i for i, run_id in enumerate(table.run_ids) if run_id not in held_out_run_ids]
    held_out_indices = [i for i, run_id in enumerate(table.run_ids) if run_id in held_out_run_ids]
    if not training_indices or not held_out_indices:
        raise ValueError("training and held-out partitions must both contain runs")

    def subset(indices: list[int]) -> SimulationTable:
        return SimulationTable(
            parameter_names=table.parameter_names,
            observable=table.observable,
            parameter_rows=tuple(table.parameter_rows[i] for i in indices),
            observable_values=tuple(table.observable_values[i] for i in indices),
            unit=table.unit,
            source=table.source,
            run_ids=tuple(table.run_ids[i] for i in indices),
            metadata=table.metadata,
        )

    return HoldoutSplit(training=subset(training_indices), held_out=subset(held_out_indices))
