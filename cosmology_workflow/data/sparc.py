"""SPARC Table 1/2 readers and a documented central-DM estimator."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from astropy.io import ascii


TABLE1_COLUMNS = (
    "Galaxy", "T", "D", "e_D", "f_D", "Inc", "e_Inc", "L36", "e_L36",
    "Reff", "SBeff", "Rdisk", "SBdisk", "MHI", "RHI", "Vflat", "e_Vflat", "Q", "Ref",
)
G_KPC_KMS2_MSUN = 4.30091e-6


def read_sparc_tables(table1_path: str | Path, table2_path: str | Path):
    """Read official MRT tables or CSVs acquired through VizieR."""
    table1_path = Path(table1_path)
    table2_path = Path(table2_path)
    if table1_path.suffix.lower() == ".csv":
        galaxies = ascii.read(table1_path, format="csv")
        _rename_first_available(galaxies, {
            "Name": "Galaxy", "i": "Inc", "e_i": "e_Inc", "Dist": "D",
            "e_Dist": "e_D", "f_Dist": "f_D", "L3.6": "L36", "Qual": "Q",
        })
    else:
        galaxies = ascii.read(
            table1_path, format="basic", header_start=97, data_start=98,
            names=TABLE1_COLUMNS, guess=False,
        )
    if table2_path.suffix.lower() == ".csv":
        curves = ascii.read(table2_path, format="csv")
        _rename_first_available(curves, {"Name": "ID", "Rad": "R", "Vbulge": "Vbul"})
    else:
        curves = ascii.read(table2_path, format="cds")
    return galaxies, curves


def _rename_first_available(table, aliases: dict[str, str]) -> None:
    """Normalize VizieR's source labels to the names used by the reader."""
    for source, target in aliases.items():
        if source in table.colnames and target not in table.colnames:
            table.rename_column(source, target)


def derive_sparc_central_dm(
    galaxies,
    curves,
    *,
    stellar_mlr: float = 0.6,
    disk_reference_mlr: float = 0.5,
    bulge_reference_mlr: float = 0.7,
    radius_factor: float = 1.35,
) -> list[dict[str, float | str]]:
    """Estimate log M_DM inside 1.35 Reff using a rotation-curve residual.

    The SPARC mass-model velocities encode reference stellar M/L values.
    Component squared velocities are rescaled linearly with M/L. This gives
    a spherical-equivalent enclosed-mass residual; negative residuals are
    excluded. Published SPARC selection cuts (inclination > 30 deg and Reff
    covered by the measured curve) are applied before interpolation.
    """
    by_name = {str(row["Galaxy"]).strip(): row for row in galaxies}
    result: list[dict[str, float | str]] = []
    curve_names = np.asarray(curves["ID"]).astype(str)
    for name, galaxy in by_name.items():
        inc = float(galaxy["Inc"])
        reff = float(galaxy["Reff"])
        target_r = radius_factor * reff
        sel = curve_names == name
        if inc <= 30 or reff <= 0 or not np.any(sel):
            continue
        rows = curves[sel]
        radius = np.asarray(rows["R"], dtype=float)
        order = np.argsort(radius)
        radius = radius[order]
        if radius.max() < reff:
            continue
        if not radius.min() <= target_r <= radius.max():
            continue
        def interp(column: str) -> float:
            return float(np.interp(target_r, radius, np.asarray(rows[column], dtype=float)[order]))

        vobs = interp("Vobs")
        vobs_err = interp("e_Vobs")
        vgas = interp("Vgas")
        vdisk = interp("Vdisk")
        vbul = interp("Vbul")
        # Published CASCO choice: Υ*=0.6; SPARC tabulates component curves
        # at Υdisk=0.5 and Υbulge=0.7 M☉/L☉.
        vbar2 = vgas**2 + (stellar_mlr / disk_reference_mlr) * vdisk**2
        vbar2 += (stellar_mlr / bulge_reference_mlr) * vbul**2
        residual_v2 = vobs**2 - vbar2
        if residual_v2 <= 0:
            continue
        mdm = residual_v2 * target_r / G_KPC_KMS2_MSUN
        # The official Table 1 L[3.6] column is in 10^9 L_sun.
        mstar = stellar_mlr * float(galaxy["L36"]) * 1.0e9
        if mdm <= 0 or mstar <= 0:
            continue
        # First-order uncertainty from measured Vobs only; M/L systematics,
        # distance covariance, and interpolation systematics remain unmodeled.
        sigma_mdm = max(2 * abs(vobs) * max(vobs_err, 0.0) * target_r / G_KPC_KMS2_MSUN, 0.0)
        sigma_log = sigma_mdm / (mdm * np.log(10))
        result.append({
            "galaxy": name,
            "log_stellar_mass": float(np.log10(mstar)),
            "log_dm_mass": float(np.log10(mdm)),
            "sigma_log_dm_mass": float(max(sigma_log, 0.03)),
            "radius_kpc": target_r,
            "dm_mass_msun": mdm,
            "stellar_mass_msun": mstar,
            "vobs_km_s": vobs,
            "vobs_error_km_s": vobs_err,
        })
    return result
