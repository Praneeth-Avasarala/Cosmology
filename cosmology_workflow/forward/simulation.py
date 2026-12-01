"""Lightweight interpolator over precomputed simulation summaries."""

from cosmology_workflow.data.data_models import SimulationTable


class SimulationSummaryEmulator:
    """Inverse-distance interpolation for a single precomputed observable.

    This deliberately simple baseline makes the simulation-to-prediction
    boundary executable without loading snapshots. It is suitable only for
    small, low-dimensional demonstrations; real analyses should validate an
    emulator against held-out runs and may replace this class entirely.
    """

    def __init__(self, simulations: SimulationTable) -> None:
        self.simulations = simulations
        self._ranges = tuple(
            (min(row[i] for row in simulations.parameter_rows),
             max(row[i] for row in simulations.parameter_rows))
            for i in range(len(simulations.parameter_names))
        )
        if any(low == high for low, high in self._ranges):
            raise ValueError("each emulator parameter must vary across training runs")

    def predict(self, parameters: tuple[float, ...]) -> float:
        """Predict the tabulated observable at one parameter point."""
        if len(parameters) != len(self.simulations.parameter_names):
            raise ValueError("parameter vector length does not match simulation table")
        if any(not low <= value <= high for value, (low, high) in zip(parameters, self._ranges)):
            raise ValueError("prediction point is outside the training parameter bounds")
        distances: list[float] = []
        for index, row in enumerate(self.simulations.parameter_rows):
            distance_squared = sum(
                ((value - known) / (high - low)) ** 2
                for value, known, (low, high) in zip(parameters, row, self._ranges)
            )
            if distance_squared == 0:
                return self.simulations.observable_values[index]
            distances.append(distance_squared)
        weights = [1.0 / distance for distance in distances]
        return sum(
            weight * value
            for weight, value in zip(weights, self.simulations.observable_values)
        ) / sum(weights)
