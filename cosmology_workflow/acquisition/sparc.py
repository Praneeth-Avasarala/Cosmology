"""Explicit SPARC retrieval from CDS/VizieR using Astroquery."""

from __future__ import annotations

import hashlib
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from .core import (
    AcquisitionPlan,
    SelectedFile,
    plan_acquisition,
    validate_storage_budget,
)

SPARC_CATALOG = "J/AJ/152/157"
SPARC_TABLES = ("J/AJ/152/157/table1", "J/AJ/152/157/table2")
SPARC_URL = "https://cdsarc.cds.unistra.fr/viz-bin/cat/J/AJ/152/157"


def plan_sparc_download(
    *, project_root: str | Path, destination: str | Path | None = None,
    max_bytes: int = 20 * 1024 * 1024,
    raw_data_dir: str | Path | None = None,
    processed_data_dir: str | Path | None = None,
) -> AcquisitionPlan:
    """Build a bounded SPARC table request; VizieR's response size is unknown."""
    root = Path(project_root)
    target = Path(destination) if destination is not None else root / "data" / "raw" / "sparc"
    return plan_acquisition(
        source_id="sparc",
        files=tuple(
            SelectedFile(table, table.rsplit("/", 1)[-1] + ".csv")
            for table in SPARC_TABLES
        ),
        destination=target,
        project_root=root,
        estimated_bytes=max_bytes + 4096,
        raw_data_dir=raw_data_dir,
        processed_data_dir=processed_data_dir,
        notes=("VizieR query is limited to the two SPARC tables; the estimate reserves 4 KiB for the manifest and actual table output is checked before staging.",),
    )


def download_sparc(
    *, project_root: str | Path, destination: str | Path | None = None,
    max_bytes: int = 20 * 1024 * 1024, row_limit: int = -1,
    vizier_server: str = "vizier.cfa.harvard.edu",
    raw_data_dir: str | Path | None = None,
    processed_data_dir: str | Path | None = None,
) -> dict[str, object]:
    """Retrieve SPARC tables and save CSV plus a SHA-256 provenance manifest.

    This performs network access only when called. Returned tables are staged
    only after checking their combined serialized size against ``max_bytes``.
    """
    if max_bytes <= 0 or row_limit == 0 or row_limit < -1:
        raise ValueError("max_bytes must be positive and row_limit must be -1 or positive")
    plan = plan_sparc_download(
        project_root=project_root,
        destination=destination,
        max_bytes=max_bytes,
        raw_data_dir=raw_data_dir,
        processed_data_dir=processed_data_dir,
    )
    validate_storage_budget(plan)
    try:
        from astroquery.vizier import Vizier
    except ImportError as exc:
        raise RuntimeError("Install the optional dependency with: pip install -e '.[astroquery]'") from exc

    client = Vizier(columns=["**"], row_limit=row_limit, vizier_server=vizier_server)
    result = client.get_catalogs(list(SPARC_TABLES))
    if len(result) != len(SPARC_TABLES):
        raise RuntimeError(f"VizieR returned {len(result)} of {len(SPARC_TABLES)} requested tables")

    target = plan.destination
    target.mkdir(parents=True, exist_ok=True)
    staged: list[tuple[Path, Path, int, str]] = []
    total = 0
    with tempfile.TemporaryDirectory(prefix="sparc-acquisition-", dir=target) as temp_dir:
        temp_root = Path(temp_dir)
        for table_id in SPARC_TABLES:
            table = result[table_id]
            filename = table_id.rsplit("/", 1)[-1] + ".csv"
            temp_path = temp_root / filename
            # The fast writer currently fails on masked columns with some
            # NumPy/Astropy combinations; the standard writer preserves them.
            table.write(temp_path, format="ascii.csv", fast_writer=False, overwrite=True)
            size = temp_path.stat().st_size
            total += size
            if total > max_bytes:
                raise ValueError(f"VizieR results exceed max_bytes ({total} > {max_bytes}); nothing was staged")
            digest = hashlib.sha256(temp_path.read_bytes()).hexdigest()
            staged.append((temp_path, target / filename, size, digest))

        for temporary, final, _size, _digest in staged:
            temporary.replace(final)

    manifest = {
        "source": "SPARC",
        "catalog_id": SPARC_CATALOG,
        "catalog_url": SPARC_URL,
        "citation": "Lelli, McGaugh & Schombert (2016), AJ, 152, 157; doi:10.3847/0004-6256/152/6/157",
        "tables": [
            {"table_id": table_id, "path": final.name, "bytes": size, "sha256": digest}
            for table_id, (_temporary, final, size, digest) in zip(SPARC_TABLES, staged)
        ],
        "row_limit": row_limit,
        "max_bytes": max_bytes,
        "vizier_server": vizier_server,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "retrieval_client": "astroquery.vizier",
    }
    manifest_path = target / "acquisition_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest
