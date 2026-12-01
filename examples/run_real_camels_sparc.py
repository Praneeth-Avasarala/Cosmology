"""Run holdout recovery and the SPARC fit on the prepared real-data tables."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from cosmology_workflow.inference.cobaya_sparc import RelationLikelihood, run_cobaya
from cosmology_workflow.workflows import load_path_config


def main(config_file: str | Path | None = None) -> None:
    paths = load_path_config(config_file)
    processed = paths.processed_data
    runs = paths.real_data_runs
    runs.mkdir(parents=True, exist_ok=True)
    simulations = processed / "camels_binned_summary.csv"
    observations = processed / "sparc_binned_summary.csv"

    recovery = RelationLikelihood(simulations, observations, holdout_a=0.5)
    _, sampler = run_cobaya(recovery, runs / "holdout_a_sn1_0p5_v2", max_samples=5000)
    samples = sampler.products()["sample"].data
    recovery_mean = float(samples["A_SN1"].mean())
    recovery_q16, recovery_q84 = (float(v) for v in samples["A_SN1"].quantile([0.16, 0.84]))
    print(f"Holdout A_SN1=0.5; posterior mean={recovery_mean:.3f}; 16-84%=[{recovery_q16:.3f}, {recovery_q84:.3f}]")
    holdout_report = {
        "path_configuration": paths.to_dict(),
        "held_out_A_SN1": 0.5,
        "training_A_SN1": recovery.a_values.tolist(),
        "common_log_stellar_mass_bins": recovery.bins.tolist(),
        "posterior_mean_A_SN1": recovery_mean,
        "posterior_16_84_A_SN1": [recovery_q16, recovery_q84],
        "truth_inside_16_84_interval": recovery_q16 <= 0.5 <= recovery_q84,
        "accepted_samples": int(len(samples)),
        "interpretation": "interpolation-recovery diagnostic, not scientific parameter validation",
    }
    (runs / "holdout_summary.json").write_text(json.dumps(holdout_report, indent=2) + "\n")

    fit = RelationLikelihood(simulations, observations)
    _, sampler = run_cobaya(fit, runs / "sparc_a_sn1_v2", max_samples=5000)
    samples = sampler.products()["sample"].data
    mean = float(samples["A_SN1"].mean())
    q16, q84 = (float(v) for v in samples["A_SN1"].quantile([0.16, 0.84]))
    report = {
        "path_configuration": paths.to_dict(),
        "common_log_stellar_mass_bins": fit.bins.tolist(),
        "observation_log_dm_mass_medians": fit.obs_values.tolist(),
        "observation_covariance_dex2": fit.covariance.tolist(),
        "prior": [float(fit.a_values[0]), float(fit.a_values[-1])],
        "posterior_mean_A_SN1": mean,
        "posterior_16_84_A_SN1": [q16, q84],
        "accepted_samples": int(len(samples)),
        "interpretation": "workflow demonstration; not an independent astrophysical constraint",
    }
    (runs / "sparc_summary.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"SPARC fit mean={mean:.3f}; 16-84%=[{q16:.3f}, {q84:.3f}]")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="TOML path configuration file")
    main(parser.parse_args().config)
