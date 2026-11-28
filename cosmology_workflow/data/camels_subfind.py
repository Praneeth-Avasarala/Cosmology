"""Readers and compact summaries for first-generation CAMELS SUBFIND catalogs."""

from __future__ import annotations

from pathlib import Path

import h5py
import numpy as np


SOLAR_MASS_H_UNITS = 1.0e10


def read_tng_catalog(path: str | Path) -> dict[str, np.ndarray | float]:
    """Read only fields needed for the z=0 A_SN1 workflow.

    Returned masses are in solar masses and radii in physical kpc. CAMELS
    SUBFIND masses and comoving radii are stored in 1e10 Msun/h and ckpc/h.
    At z=0, physical and comoving kpc are equal.
    """
    with h5py.File(path, "r") as h5:
        header = h5["Header"].attrs
        h = float(header["HubbleParam"])
        z = float(header["Redshift"])
        sub = h5["Subhalo"]
        mass = np.asarray(sub["SubhaloMassType"], dtype=np.float64)
        half_mass = np.asarray(sub["SubhaloMassInHalfRadType"], dtype=np.float64)
        half_radius = np.asarray(sub["SubhaloHalfmassRadType"], dtype=np.float64)
        sfr = np.asarray(sub["SubhaloSFR"], dtype=np.float64)
        particle_counts = np.asarray(sub["SubhaloLenType"], dtype=np.int64)
        data: dict[str, np.ndarray | float] = {
            "stellar_mass_msun": mass[:, 4] * SOLAR_MASS_H_UNITS / h,
            "dm_mass_half_msun": half_mass[:, 1] * SOLAR_MASS_H_UNITS / h,
            "stellar_mass_half_msun": half_mass[:, 4] * SOLAR_MASS_H_UNITS / h,
            "stellar_half_radius_kpc": half_radius[:, 4] / h / (1.0 + z),
            "sfr_msun_per_yr": sfr,
            "stellar_particle_count": particle_counts[:, 4],
            "hubble_param": h,
            "redshift": z,
        }
    return data


def select_tng_galaxies(data: dict[str, np.ndarray | float]) -> dict[str, np.ndarray]:
    """Apply the published star-forming and resolution/central-DM cuts."""
    mstar = np.asarray(data["stellar_mass_msun"])
    mdm = np.asarray(data["dm_mass_half_msun"])
    rhalf = np.asarray(data["stellar_half_radius_kpc"])
    sfr = np.asarray(data["sfr_msun_per_yr"])
    nstar = np.asarray(data["stellar_particle_count"])
    ssfr = np.divide(sfr, mstar, out=np.zeros_like(sfr), where=mstar > 0)
    # TNG softening at z=0 is 0.5 ckpc/h. Published CASCO selection uses
    # R_half > minimum softening, N_star,half > 50, f_DM > 0, and log sSFR > -10.5.
    # Half-radius stellar mass is used for N_star,half as in the paper.
    mstar_half = np.asarray(data["stellar_mass_half_msun"])
    nstar_half = mstar_half / 1.89e7
    mask = (
        (mstar > 0) & (mdm > 0) & (rhalf > 0.5 / float(data["hubble_param"]))
        & (nstar_half > 50) & (ssfr > 0) & (np.log10(np.maximum(ssfr, 1e-100)) > -10.5)
        & (nstar > 0)
    )
    return {key: np.asarray(value)[mask] for key, value in data.items() if isinstance(value, np.ndarray)}


def binned_median_log_relation(
    log_stellar_mass: np.ndarray,
    log_dm_mass: np.ndarray,
    bin_edges: np.ndarray,
    *,
    minimum_count: int = 3,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return centers, median log DM mass, and counts for populated bins."""
    log_stellar_mass = np.asarray(log_stellar_mass, dtype=float)
    log_dm_mass = np.asarray(log_dm_mass, dtype=float)
    centers: list[float] = []
    medians: list[float] = []
    counts: list[int] = []
    for low, high in zip(bin_edges[:-1], bin_edges[1:]):
        selected = (log_stellar_mass >= low) & (log_stellar_mass < high)
        selected &= np.isfinite(log_dm_mass)
        if int(selected.sum()) >= minimum_count:
            centers.append(float((low + high) / 2))
            medians.append(float(np.median(log_dm_mass[selected])))
            counts.append(int(selected.sum()))
    return np.asarray(centers), np.asarray(medians), np.asarray(counts)
