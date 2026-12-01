"""Cobaya likelihood and runners for the one-parameter CAMELS–SPARC fit."""

from __future__ import annotations

import csv
import os
from pathlib import Path

import numpy as np


class RelationLikelihood:
    """Gaussian likelihood for binned log M_DM versus log Mstar."""

    def __init__(self, simulation_csv: str | Path, observation_csv: str | Path, *, holdout_a: float | None = None):
        with Path(simulation_csv).open(newline="", encoding="utf-8") as stream:
            sims = list(csv.DictReader(stream))
        with Path(observation_csv).open(newline="", encoding="utf-8") as stream:
            obs = list(csv.DictReader(stream))
        by_run: dict[float, dict[float, float]] = {}
        for row in sims:
            by_run.setdefault(float(row["A_SN1"]), {})[
                float(row["log_stellar_mass_bin_center"])
            ] = float(row["log_dm_mass_median"])
        if holdout_a is not None:
            if holdout_a not in by_run:
                raise ValueError(f"A_SN1={holdout_a} is not present in the simulation table")
            pseudo_observation = by_run.pop(holdout_a)
            obs_by_bin = {b: (v, 0.05) for b, v in pseudo_observation.items()}
        else:
            obs_by_bin = {}
            for row in obs:
                obs_by_bin[float(row["log_stellar_mass_bin_center"])] = (
                    float(row["log_dm_mass_median"]), float(row["sampling_error_dex"])
                )
        common_bins = sorted(set.intersection(*(set(values) for values in by_run.values())) & set(obs_by_bin))
        if len(common_bins) < 2:
            raise ValueError(f"need at least two common populated bins; found {common_bins}")
        self.a_values = np.asarray(sorted(by_run), dtype=float)
        self.bins = np.asarray(common_bins, dtype=float)
        self.sim_values = np.asarray([[by_run[a][b] for b in common_bins] for a in self.a_values])
        self.obs_values = np.asarray([obs_by_bin[b][0] for b in common_bins])
        self.sigma = np.asarray([obs_by_bin[b][1] for b in common_bins])
        # Add a shared 0.10 dex systematic term (mass-to-light ratio,
        # distance/calibration, and estimator) as fully correlated across bins.
        self.covariance = np.diag(np.maximum(self.sigma, 0.02) ** 2) + np.full(
            (len(common_bins), len(common_bins)), 0.10**2
        )
        self._chol = np.linalg.cholesky(self.covariance)

    def loglike(self, A_SN1: float) -> float:
        if not self.a_values[0] <= A_SN1 <= self.a_values[-1]:
            return -np.inf
        prediction = np.asarray([
            np.interp(A_SN1, self.a_values, self.sim_values[:, index])
            for index in range(len(self.bins))
        ])
        residual = np.linalg.solve(self._chol, self.obs_values - prediction)
        return float(-0.5 * np.dot(residual, residual) - np.log(np.diag(self._chol)).sum())


def run_cobaya(likelihood: RelationLikelihood, output_prefix: str | Path, *, max_samples: int = 5000):
    """Run Cobaya MCMC with a uniform prior over the simulated A_SN1 range."""
    from cobaya.run import run

    # Cobaya stores user configuration under XDG_CONFIG_HOME. Keep this
    # reproducible and writable beside the run outputs instead of relying on
    # machine-global home-directory state.
    output_prefix = Path(output_prefix).resolve()
    output_prefix.parent.mkdir(parents=True, exist_ok=True)
    config_home = output_prefix.parent / ".config"
    config_home.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("XDG_CONFIG_HOME", str(config_home))

    info = {
        "params": {"A_SN1": {"prior": {"min": float(likelihood.a_values[0]),
                                          "max": float(likelihood.a_values[-1])}}},
        "likelihood": {"camels_sparc_relation": {"external": likelihood.loglike}},
        "sampler": {"mcmc": {"max_samples": max_samples, "Rminus1_stop": 0.01,
                              "burn_in": 0.3, "learn_proposal": True}},
        "output": str(output_prefix),
    }
    return run(info)
