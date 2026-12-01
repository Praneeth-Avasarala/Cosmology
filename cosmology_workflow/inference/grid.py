"""A small dependency-free grid posterior for smoke-scale demonstrations."""

from dataclasses import dataclass
from itertools import product
from math import exp, isclose, isfinite, log, pi, sqrt
from typing import Callable, Mapping, Sequence

from cosmology_workflow.data.data_models import MeasurementSet


ForwardModel = Callable[[tuple[float, ...]], Sequence[float]]


@dataclass(frozen=True)
class GridPosterior:
    parameter_names: tuple[str, ...]
    parameter_points: tuple[tuple[float, ...], ...]
    log_likelihoods: tuple[float, ...]
    probabilities: tuple[float, ...]

    def mean(self, parameter: str) -> float:
        index = self.parameter_names.index(parameter)
        return sum(point[index] * probability for point, probability in zip(self.parameter_points, self.probabilities))

    def maximum_posterior_point(self) -> Mapping[str, float]:
        point = self.parameter_points[self.probabilities.index(max(self.probabilities))]
        return dict(zip(self.parameter_names, point))


def run_grid_inference(
    measurements: MeasurementSet,
    forward_model: ForwardModel,
    parameter_grid: Mapping[str, Sequence[float]],
) -> GridPosterior:
    """Evaluate a uniform-prior Cartesian grid with Gaussian errors.

    Grid axes must be evenly spaced, corresponding to a uniform prior with
    equal quadrature weights. A supplied measurement covariance is used for a
    multivariate Gaussian likelihood; otherwise standard deviations define
    independent diagonal errors. This is intended for small grids, not as a
    substitute for a production sampler.
    """
    names = tuple(parameter_grid)
    axes = tuple(tuple(parameter_grid[name]) for name in names)
    if not names or any(not axis for axis in axes):
        raise ValueError("parameter_grid must contain non-empty axes")
    for name, axis in zip(names, axes):
        if any(not isfinite(value) for value in axis):
            raise ValueError(f"grid for {name} must contain finite values")
        if len(set(axis)) != len(axis) or tuple(sorted(axis)) != axis:
            raise ValueError(f"grid for {name} must be strictly increasing")
        if len(axis) > 2:
            steps = [right - left for left, right in zip(axis, axis[1:])]
            if any(not isclose(step, steps[0], rel_tol=1e-8, abs_tol=1e-12) for step in steps[1:]):
                raise ValueError(f"grid for {name} must be evenly spaced")
    n_values = len(measurements.values)
    covariance = measurements.covariance or tuple(
        tuple(
            measurements.standard_deviations[i] ** 2 if i == j else 0.0
            for j in range(n_values)
        )
        for i in range(n_values)
    )
    cholesky = _cholesky_factor(covariance)
    log_determinant_half = sum(log(cholesky[i][i]) for i in range(n_values))

    points = tuple(tuple(point) for point in product(*axes))
    log_likelihoods: list[float] = []
    for point in points:
        predictions = tuple(forward_model(point))
        if len(predictions) != n_values:
            raise ValueError("forward model output length must match measurements")
        residual = tuple(
            observed - predicted
            for observed, predicted in zip(measurements.values, predictions)
        )
        whitened = _solve_lower_triangular(cholesky, residual)
        chi_squared = sum(value * value for value in whitened)
        log_likelihoods.append(
            -0.5 * chi_squared
            - log_determinant_half
            - 0.5 * n_values * log(2 * pi)
        )
    peak = max(log_likelihoods)
    unnormalized = [exp(value - peak) for value in log_likelihoods]
    normalization = sum(unnormalized)
    return GridPosterior(
        parameter_names=names,
        parameter_points=points,
        log_likelihoods=tuple(log_likelihoods),
        probabilities=tuple(value / normalization for value in unnormalized),
    )


def _cholesky_factor(
    covariance: Sequence[Sequence[float]],
) -> tuple[tuple[float, ...], ...]:
    """Factor a symmetric positive-definite matrix without extra dependencies."""
    n = len(covariance)
    lower = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            remainder = covariance[i][j] - sum(
                lower[i][k] * lower[j][k] for k in range(j)
            )
            if i == j:
                if remainder <= 0.0:
                    raise ValueError("measurement covariance must be positive definite")
                lower[i][j] = sqrt(remainder)
            else:
                lower[i][j] = remainder / lower[j][j]
    return tuple(tuple(row) for row in lower)


def _solve_lower_triangular(
    lower: Sequence[Sequence[float]],
    vector: Sequence[float],
) -> tuple[float, ...]:
    """Return the solution to ``lower @ solution = vector``."""
    solution: list[float] = []
    for i, value in enumerate(vector):
        remainder = value - sum(lower[i][j] * solution[j] for j in range(i))
        solution.append(remainder / lower[i][i])
    return tuple(solution)
