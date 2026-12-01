"""Data acquisition plans and storage-budget checks."""

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

MB = 1_000_000
DEFAULT_RAW_LIMIT_BYTES = 500 * MB
DEFAULT_WORKING_DATA_LIMIT_BYTES = 1_000 * MB


@dataclass(frozen=True)
class SelectedFile:
    source_path: str
    destination: str
    size_bytes: int | None = None
    checksum: str | None = None

    def __post_init__(self) -> None:
        if not self.source_path or not self.destination:
            raise ValueError("source_path and destination must be non-empty")
        if self.size_bytes is not None and self.size_bytes < 0:
            raise ValueError("size_bytes cannot be negative")


@dataclass(frozen=True)
class AcquisitionPlan:
    source_id: str
    destination: Path
    files: tuple[SelectedFile, ...]
    estimated_bytes: int | None
    existing_raw_bytes: int
    existing_working_bytes: int
    raw_limit_bytes: int
    working_limit_bytes: int
    notes: tuple[str, ...] = ()

    @property
    def estimate_known(self) -> bool:
        return self.estimated_bytes is not None

    @property
    def within_limits(self) -> bool:
        return (
            self.estimated_bytes is not None
            and self.existing_raw_bytes + self.estimated_bytes <= self.raw_limit_bytes
            and self.existing_working_bytes + self.estimated_bytes <= self.working_limit_bytes
        )

    def summary(self) -> dict[str, object]:
        return {
            "source_id": self.source_id,
            "destination": str(self.destination),
            "file_count": len(self.files),
            "estimated_bytes": self.estimated_bytes,
            "estimate_known": self.estimate_known,
            "existing_raw_bytes": self.existing_raw_bytes,
            "existing_working_bytes": self.existing_working_bytes,
            "raw_limit_bytes": self.raw_limit_bytes,
            "working_limit_bytes": self.working_limit_bytes,
            "within_limits": self.within_limits,
            "files": [
                {"source_path": f.source_path, "destination": f.destination,
                 "size_bytes": f.size_bytes, "checksum": f.checksum}
                for f in self.files
            ],
            "notes": list(self.notes),
        }


def _directory_bytes(directory: Path) -> int:
    if not directory.exists():
        return 0
    return sum(p.stat().st_size for p in directory.rglob("*") if p.is_file())


def data_footprint(
    root: str | Path,
    *,
    raw_data_dir: str | Path | None = None,
    processed_data_dir: str | Path | None = None,
) -> int:
    """Return bytes in the configured raw and processed data directories."""
    root = Path(root)
    raw = Path(raw_data_dir) if raw_data_dir is not None else root / "data" / "raw"
    processed = (
        Path(processed_data_dir)
        if processed_data_dir is not None
        else root / "data" / "processed"
    )
    return _directory_bytes(raw) + _directory_bytes(processed)


def plan_acquisition(
    *,
    source_id: str,
    files: Iterable[SelectedFile],
    destination: str | Path,
    project_root: str | Path,
    estimated_bytes: int | None = None,
    raw_limit_bytes: int = DEFAULT_RAW_LIMIT_BYTES,
    working_limit_bytes: int = DEFAULT_WORKING_DATA_LIMIT_BYTES,
    raw_data_dir: str | Path | None = None,
    processed_data_dir: str | Path | None = None,
    notes: Iterable[str] = (),
) -> AcquisitionPlan:
    """Build a data acquisition plan without network access."""
    selected = tuple(files)
    if not source_id.strip():
        raise ValueError("source_id must be non-empty")
    if not selected:
        raise ValueError("select at least one file or product")
    if estimated_bytes is not None and estimated_bytes < 0:
        raise ValueError("estimated_bytes cannot be negative")
    known_sizes = [item.size_bytes for item in selected]
    if estimated_bytes is None and all(size is not None for size in known_sizes):
        estimated_bytes = sum(size for size in known_sizes if size is not None)
    project_root = Path(project_root)
    raw_root = Path(raw_data_dir) if raw_data_dir is not None else project_root / "data" / "raw"
    processed_root = (
        Path(processed_data_dir)
        if processed_data_dir is not None
        else project_root / "data" / "processed"
    )
    existing_raw = _directory_bytes(raw_root)
    existing_working = existing_raw + _directory_bytes(processed_root)
    return AcquisitionPlan(
        source_id=source_id,
        destination=Path(destination),
        files=selected,
        estimated_bytes=estimated_bytes,
        existing_raw_bytes=existing_raw,
        existing_working_bytes=existing_working,
        raw_limit_bytes=raw_limit_bytes,
        working_limit_bytes=working_limit_bytes,
        notes=tuple(notes),
    )


def validate_storage_budget(plan: AcquisitionPlan) -> None:
    """Reject unknown or over-budget plans before a provider starts transfer."""
    if plan.estimated_bytes is None:
        raise ValueError("download size is unknown; narrow the request or supply a size estimate")
    if plan.existing_raw_bytes + plan.estimated_bytes > plan.raw_limit_bytes:
        raise ValueError("download would exceed the 500 MB raw-data limit")
    if plan.existing_working_bytes + plan.estimated_bytes > plan.working_limit_bytes:
        raise ValueError("download would exceed the 1 GB working-data limit")
