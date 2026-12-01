"""Build auditable compact CAMELS and SPARC tables from approved raw inputs."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Mapping

import numpy as np

from cosmology_workflow.data.camels_subfind import (
    binned_median_log_relation,
    read_tng_catalog,
    select_tng_galaxies,
)
from cosmology_workflow.data.sparc import derive_sparc_central_dm, read_sparc_tables
from cosmology_workflow.workflows import load_path_config


PARAMETERS = {
    "1P_p3_n2_groups_090.hdf5": 0.25,
    "1P_p3_n1_groups_090.hdf5": 0.5,
    "1P_p3_0_groups_090.hdf5": 1.0,
    "1P_p3_1_groups_090.hdf5": 2.0,
    "1P_p3_2_groups_090.hdf5": 4.0,
}
BIN_EDGES = np.arange(6.5, 12.01, 0.5)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def build(
    raw_dir: Path,
    output_dir: Path,
    *,
    camels_catalog_dir: Path | None = None,
    sparc_dir: Path | None = None,
    path_configuration: Mapping[str, object] | None = None,
) -> dict:
    raw_dir = Path(raw_dir)
    camels_catalog_dir = (
        Path(camels_catalog_dir)
        if camels_catalog_dir is not None
        else raw_dir / "camels" / "illustrisTNG_1P"
    )
    sparc_dir = Path(sparc_dir) if sparc_dir is not None else raw_dir / "sparc"
    output_dir.mkdir(parents=True, exist_ok=True)
    sparc_table1 = _first_existing(
        sparc_dir / "SPARC_Lelli2016c.mrt", sparc_dir / "table1.csv"
    )
    sparc_table2 = _first_existing(
        sparc_dir / "MassModels_Lelli2016c.mrt", sparc_dir / "table2.csv"
    )
    galaxies, curves = read_sparc_tables(
        sparc_table1, sparc_table2
    )
    observations = derive_sparc_central_dm(galaxies, curves)
    sparc_csv = output_dir / "sparc_central_dm.csv"
    with sparc_csv.open("w", newline="", encoding="utf-8") as stream:
        fields = list(observations[0])
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(observations)
    obs_centers, obs_medians, obs_counts = binned_median_log_relation(
        np.asarray([row["log_stellar_mass"] for row in observations]),
        np.asarray([row["log_dm_mass"] for row in observations]),
        BIN_EDGES,
    )
    obs_by_bin = {float(row["log_stellar_mass"]): [] for row in observations}
    for row in observations:
        index = int(np.searchsorted(BIN_EDGES, float(row["log_stellar_mass"]), side="right") - 1)
        if 0 <= index < len(BIN_EDGES) - 1:
            obs_by_bin.setdefault(float((BIN_EDGES[index] + BIN_EDGES[index + 1]) / 2), []).append(
                float(row["log_dm_mass"])
            )
    binned_obs = []
    for center, median, count in zip(obs_centers, obs_medians, obs_counts):
        values = np.asarray(obs_by_bin[float(center)])
        mad = float(1.4826 * np.median(np.abs(values - np.median(values))))
        galaxies_in_bin = [row for row in observations if int(np.searchsorted(
            BIN_EDGES, float(row["log_stellar_mass"]), side="right") - 1
        ) == int(np.searchsorted(BIN_EDGES, float(center), side="right") - 1)]
        sampling_error = mad / np.sqrt(int(count))
        velocity_measurement_error = np.sqrt(np.mean([
            float(row["sigma_log_dm_mass"]) ** 2 for row in galaxies_in_bin
        ]) / int(count))
        binned_obs.append({"log_stellar_mass_bin_center": float(center),
                           "log_dm_mass_median": float(median),
                           "sampling_error_dex": float(np.hypot(sampling_error, velocity_measurement_error)),
                           "count": int(count)})
    binned_obs_csv = output_dir / "sparc_binned_summary.csv"
    with binned_obs_csv.open("w", newline="", encoding="utf-8") as stream:
        fields = ["log_stellar_mass_bin_center", "log_dm_mass_median", "sampling_error_dex", "count"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(binned_obs)

    camels_dir = camels_catalog_dir
    summaries: list[dict] = []
    sample_sizes: dict[str, int] = {}
    for filename, a_sn1 in PARAMETERS.items():
        path = camels_dir / filename
        selected = select_tng_galaxies(read_tng_catalog(path))
        mstar = np.asarray(selected["stellar_mass_msun"])
        mdm = np.asarray(selected["dm_mass_half_msun"])
        valid = (mstar > 0) & (mdm > 0)
        centers, medians, counts = binned_median_log_relation(
            np.log10(mstar[valid]), np.log10(mdm[valid]), BIN_EDGES
        )
        sample_sizes[filename] = int(valid.sum())
        summaries.extend(
            {"run_id": filename.removesuffix("_groups_090.hdf5"), "A_SN1": a_sn1,
             "log_stellar_mass_bin_center": float(center), "log_dm_mass_median": float(median),
             "count": int(count)}
            for center, median, count in zip(centers, medians, counts)
        )
    camels_csv = output_dir / "camels_binned_summary.csv"
    with camels_csv.open("w", newline="", encoding="utf-8") as stream:
        fields = ["run_id", "A_SN1", "log_stellar_mass_bin_center", "log_dm_mass_median", "count"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(summaries)

    raw_roots = {raw_dir, camels_catalog_dir, sparc_dir}
    raw_files = sorted({
        path for root in raw_roots if root.exists()
        for path in root.rglob("*") if path.is_file()
    })
    manifest = {
        "created_by": "cosmology_workflow.workflows.real_data",
        "path_configuration": dict(path_configuration or {}),
        "source_urls": {
            "camels_catalog_mirror": "https://users.flatironinstitute.org/~camels/FOF_Subfind/IllustrisTNG/",
            "camels_documentation": "https://camels.readthedocs.io/en/latest/organization.html",
            "sparc_table1": "https://astroweb.cwru.edu/SPARC/SPARC_Lelli2016c.mrt",
            "sparc_table2": "https://astroweb.cwru.edu/SPARC/MassModels_Lelli2016c.mrt",
        },
        "camels_suite": "IllustrisTNG L25n256 1P, groups_090, z=0",
        "camels_parameter": "A_SN1; values mapped from WindEnergyIn1e51erg / 3.6",
        "camels_selection": "Rhalf > 0.5 ckpc/h; Nstar,half > 50; MDM,half > 0; log10(sSFR/yr^-1) > -10.5",
        "sparc_selection": "inclination > 30 deg; curve covers Reff and target 1.35 Reff",
        "sparc_estimator": "rotation-curve residual; M/L=0.6, SPARC reference disk/bulge M/L=0.5/0.7",
        "bin_edges_log10_mstar_msun": BIN_EDGES.tolist(),
        "min_galaxies_per_bin": 3,
        "n_sparc_derived": len(observations),
        "camels_selected_counts": sample_sizes,
        "raw_files": [{"path": str(p), "bytes": p.stat().st_size, "sha256": sha256(p)} for p in raw_files],
        "derived_files": {
            sparc_csv.name: {"bytes": sparc_csv.stat().st_size, "sha256": sha256(sparc_csv)},
            binned_obs_csv.name: {"bytes": binned_obs_csv.stat().st_size, "sha256": sha256(binned_obs_csv)},
            camels_csv.name: {"bytes": camels_csv.stat().st_size, "sha256": sha256(camels_csv)},
        },
        "limitations": [
            "SPARC component-velocity residual is a spherical-equivalent estimator, not a full dynamical decomposition.",
            "SPARC velocity error propagation omits distance covariance and stellar M/L systematics.",
            "Requiring curve coverage to 1.35 Reff is stricter than the published Reff-coverage cut.",
            "SPARC selection is not complete or volume limited.",
        ],
    }
    manifest_path = output_dir / "data_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def _first_existing(*paths: Path) -> Path:
    for path in paths:
        if path.is_file():
            return path
    expected = ", ".join(str(path) for path in paths)
    raise FileNotFoundError(f"Required source table was not found; expected one of: {expected}")


def main(config_file: str | Path | None = None) -> None:
    paths = load_path_config(config_file)
    result = build(
        paths.raw_data,
        paths.processed_data,
        camels_catalog_dir=paths.camels_catalogs,
        sparc_dir=paths.sparc_tables,
        path_configuration=paths.to_dict(),
    )
    print(json.dumps({k: result[k] for k in ("n_sparc_derived", "camels_selected_counts")}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="TOML path configuration file")
    main(parser.parse_args().config)
