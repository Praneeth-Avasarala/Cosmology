"""A small dependency-free grid posterior for smoke-scale demonstrations."""

from dataclasses import dataclass
from itertools import product
from math import exp, isclose, isfinite, log, pi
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
    """Evaluate a uniform-prior Cartesian grid with diagonal Gaussian errors.

    Grid axes must be evenly spaced, corresponding to a uniform prior with
    equal quadrature weights. This is intended for small examples and
    recovery checks, not as a substitute for a production sampler.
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
    points = tuple(tuple(point) for point in product(*axes))
    log_likelihoods: list[float] = []
    for point in points:
        predictions = tuple(forward_model(point))
        if len(predictions) != len(measurements.values):
            raise ValueError("forward model output length must match measurements")
        log_likelihoods.append(sum(
            -0.5 * ((observed - predicted) / sigma) ** 2
            - log(sigma * (2 * pi) ** 0.5)
            for observed, predicted, sigma in zip(
                measurements.values, predictions, measurements.standard_deviations
            )
        ))
    peak = max(log_likelihoods)
    unnormalized = [exp(value - peak) for value in log_likelihoods]
    normalization = sum(unnormalized)
    return GridPosterior(
        parameter_names=names,
        parameter_points=points,
        log_likelihoods=tuple(log_likelihoods),
        probabilities=tuple(value / normalization for value in unnormalized),
    )
