"""Lightweight data models for tabular scientific measurements and summaries."""

from dataclasses import dataclass, field
from math import isfinite
from typing import Mapping


@dataclass(frozen=True)
class MeasurementSet:
    """Observed values with standard deviations and provenance metadata.

    ``values`` and ``standard_deviations`` refer to the same ordered
    observable vector. This initial model represents diagonal Gaussian
    uncertainties only; correlated measurements need an explicit covariance
    model before they can be passed to a likelihood.
    """

    observable: str
    values: tuple[float, ...]
    standard_deviations: tuple[float, ...]
    unit: str
    source: str
    metadata: Mapping[str, str] = field(default_factory=dict)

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
