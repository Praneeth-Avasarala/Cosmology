"""Download planning and local storage preflight."""

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

MB = 1_000_000
DEFAULT_RAW_LIMIT_BYTES = 500 * MB
DEFAULT_WORKING_DATA_LIMIT_BYTES = 1_000 * MB


@dataclass(frozen=True)
class PlannedFile:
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
    files: tuple[PlannedFile, ...]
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


def data_footprint(root: str | Path) -> int:
    """Return bytes in the raw and processed data directories beneath root."""
    root = Path(root)
    return _directory_bytes(root / "data" / "raw") + _directory_bytes(root / "data" / "processed")


def preflight(
    *,
    source_id: str,
    files: Iterable[PlannedFile],
    destination: str | Path,
    project_root: str | Path,
    estimated_bytes: int | None = None,
    raw_limit_bytes: int = DEFAULT_RAW_LIMIT_BYTES,
    working_limit_bytes: int = DEFAULT_WORKING_DATA_LIMIT_BYTES,
    notes: Iterable[str] = (),
) -> AcquisitionPlan:
    """Build a plan without network access; unknown file sizes stay explicit."""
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
    existing_raw = _directory_bytes(project_root / "data" / "raw")
    existing_working = existing_raw + _directory_bytes(project_root / "data" / "processed")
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


def require_within_limits(plan: AcquisitionPlan) -> None:
    """Reject unknown or over-budget plans before a provider starts transfer."""
    if plan.estimated_bytes is None:
        raise ValueError("download size is unknown; narrow the request or supply a size estimate")
    if plan.existing_raw_bytes + plan.estimated_bytes > plan.raw_limit_bytes:
        raise ValueError("download would exceed the 500 MB raw-data limit")
    if plan.existing_working_bytes + plan.estimated_bytes > plan.working_limit_bytes:
        raise ValueError("download would exceed the 1 GB working-data limit")
