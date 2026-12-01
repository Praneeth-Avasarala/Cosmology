"""Readers for small, researcher-prepared CSV summaries.

These readers intentionally operate on summary tables, not large simulation
snapshots. Source-specific CAMELS and SPARC parsers can be added once their
selected releases and observable definitions are fixed.
"""

import csv
from pathlib import Path

from .data_models import MeasurementSet, SimulationTable


def read_measurements_csv(
    path: str | Path,
    *,
    observable: str,
    value_column: str,
    uncertainty_column: str,
    unit: str,
) -> MeasurementSet:
    """Read value and standard-deviation columns from a CSV file."""
    source_path = Path(path)
    with source_path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        _require_columns(reader.fieldnames, (value_column, uncertainty_column))
        rows = list(reader)
    if not rows:
        raise ValueError(f"no measurements found in {source_path}")
    values, errors = _parse_numeric_columns(rows, value_column, uncertainty_column)
    return MeasurementSet(
        observable=observable,
        values=tuple(values),
        standard_deviations=tuple(errors),
        unit=unit,
        source=str(source_path),
    )


def read_simulation_csv(
    path: str | Path,
    *,
    parameter_columns: tuple[str, ...],
    observable_column: str,
    observable: str,
    unit: str,
    run_id_column: str = "run_id",
) -> SimulationTable:
    """Read run parameters and one precomputed observable from CSV."""
    source_path = Path(path)
    with source_path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        _require_columns(reader.fieldnames, (*parameter_columns, observable_column, run_id_column))
        rows = list(reader)
    if not rows:
        raise ValueError(f"no simulation runs found in {source_path}")
    parameters: list[tuple[float, ...]] = []
    outputs: list[float] = []
    run_ids: list[str] = []
    for line_number, row in enumerate(rows, start=2):
        try:
            parameters.append(tuple(float(row[name]) for name in parameter_columns))
            outputs.append(float(row[observable_column]))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"invalid number on CSV line {line_number}") from exc
        run_id = (row[run_id_column] or "").strip()
        if not run_id:
            raise ValueError(f"missing run id on CSV line {line_number}")
        run_ids.append(run_id)
    return SimulationTable(
        parameter_names=parameter_columns,
        observable=observable,
        parameter_rows=tuple(parameters),
        observable_values=tuple(outputs),
        unit=unit,
        source=str(source_path),
        run_ids=tuple(run_ids),
    )


def _require_columns(fieldnames: list[str] | None, required: tuple[str, ...]) -> None:
    available = set(fieldnames or ())
    missing = [name for name in required if name not in available]
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(missing)}")


def _parse_numeric_columns(
    rows: list[dict[str, str]], value_column: str, uncertainty_column: str
) -> tuple[list[float], list[float]]:
    values: list[float] = []
    errors: list[float] = []
    for line_number, row in enumerate(rows, start=2):
        try:
            values.append(float(row[value_column]))
            errors.append(float(row[uncertainty_column]))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"invalid number on CSV line {line_number}") from exc
    return values, errors
