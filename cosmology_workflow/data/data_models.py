"""Lightweight data models for tabular scientific measurements and summaries."""

from dataclasses import dataclass, field
from math import isclose, isfinite
from typing import Mapping


@dataclass(frozen=True)
class MeasurementSet:
    """Observed values with uncertainties and provenance metadata.

    ``values`` and ``standard_deviations`` refer to the same ordered
    observable vector. ``covariance`` optionally supplies the full covariance
    matrix for correlated Gaussian measurements. When supplied, its diagonal
    must agree with the squared standard deviations.
    """

    observable: str
    values: tuple[float, ...]
    standard_deviations: tuple[float, ...]
    unit: str
    source: str
    metadata: Mapping[str, str] = field(default_factory=dict)
    covariance: tuple[tuple[float, ...], ...] | None = None

    def __post_init__(self) -> None:
        if not self.observable.strip():
            raise ValueError("observable must be a non-empty name")
        if not self.values:
            raise ValueError("measurement set must contain at least one value")
        if len(self.values) != len(self.standard_deviations):
            raise ValueError("values and standard_deviations must have equal length")
        if any(not isfinite(value) for value in self.values):
            raise ValueError("measurement values must be finite")
        if any(not isfinite(sigma) for sigma in self.standard_deviations):
            raise ValueError("standard deviations must be finite")
        if any(sigma <= 0 for sigma in self.standard_deviations):
            raise ValueError("all standard deviations must be positive")
        if self.covariance is not None:
            n_values = len(self.values)
            if len(self.covariance) != n_values or any(
                len(row) != n_values for row in self.covariance
            ):
                raise ValueError("covariance must be a square matrix matching values")
            if any(not isfinite(value) for row in self.covariance for value in row):
                raise ValueError("covariance entries must be finite")
            for i in range(n_values):
                if not isclose(
                    self.covariance[i][i],
                    self.standard_deviations[i] ** 2,
                    rel_tol=1e-8,
                    abs_tol=1e-12,
                ):
                    raise ValueError(
                        "covariance diagonal must match squared standard_deviations"
                    )
                for j in range(i):
                    if not isclose(
                        self.covariance[i][j],
                        self.covariance[j][i],
                        rel_tol=1e-8,
                        abs_tol=1e-12,
                    ):
                        raise ValueError("covariance must be symmetric")
        if not self.unit.strip() or not self.source.strip():
            raise ValueError("unit and source must be non-empty")


@dataclass(frozen=True)
class SimulationTable:
    """A compact table of simulation parameters and derived observables.

    Rows can point to precomputed CAMELS summaries, so workflows do not need
    to load particle snapshots. Column meanings and units are kept explicit.
    """

    parameter_names: tuple[str, ...]
    observable: str
    parameter_rows: tuple[tuple[float, ...], ...]
    observable_values: tuple[float, ...]
    unit: str
    source: str
    run_ids: tuple[str, ...]
    metadata: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        n = len(self.parameter_rows)
        if not self.parameter_names or not self.observable:
            raise ValueError("parameter_names and observable must be specified")
        if n == 0 or len(self.observable_values) != n or len(self.run_ids) != n:
            raise ValueError("simulation rows, values, and run_ids must be non-empty and aligned")
        if any(len(row) != len(self.parameter_names) for row in self.parameter_rows):
            raise ValueError("each parameter row must match parameter_names")
        if any(not isfinite(value) for row in self.parameter_rows for value in row):
            raise ValueError("simulation parameters must be finite")
        if any(not isfinite(value) for value in self.observable_values):
            raise ValueError("simulation observables must be finite")
        if len(set(self.run_ids)) != len(self.run_ids):
            raise ValueError("run_ids must be unique")
        if not self.unit.strip() or not self.source.strip():
            raise ValueError("unit and source must be non-empty")
