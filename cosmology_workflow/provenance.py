"""Structured, caller-supplied provenance for comparable workflow runs."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Mapping


@dataclass(frozen=True)
class ComponentProvenance:
    """Identity and effective settings for one replaceable workflow component."""

    component_id: str
    version: str | None = None
    configuration: Mapping[str, object] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.component_id.strip():
            raise ValueError("component_id must be non-empty")


@dataclass(frozen=True)
class InputFileProvenance:
    """Optional identity details for a source file used by a run."""

    path: str
    size_bytes: int | None = None
    sha256: str | None = None

    def __post_init__(self) -> None:
        if not self.path.strip():
            raise ValueError("input file path must be non-empty")
        if self.size_bytes is not None and self.size_bytes < 0:
            raise ValueError("size_bytes cannot be negative")
        if self.sha256 is not None and (
            len(self.sha256) != 64
            or any(char not in "0123456789abcdefABCDEF" for char in self.sha256)
        ):
            raise ValueError("sha256 must contain 64 hexadecimal characters")


@dataclass(frozen=True)
class DataSourceProvenance:
    """Dataset identity and available source-file provenance."""

    source_id: str
    dataset: str
    release: str | None = None
    locator: str | None = None
    files: tuple[InputFileProvenance, ...] = ()
    metadata: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.source_id.strip() or not self.dataset.strip():
            raise ValueError("source_id and dataset must be non-empty")


@dataclass(frozen=True)
class RunProvenance:
    """Researcher-provided source, preparation, and forward-model details."""

    data_sources: tuple[DataSourceProvenance, ...]
    preparation: ComponentProvenance
    forward_model: ComponentProvenance

    def __post_init__(self) -> None:
        if not self.data_sources:
            raise ValueError("at least one data source must be recorded")

    def to_dict(self) -> dict[str, object]:
        """Return JSON-ready provenance; nested configurations must be JSON-safe."""
        return {
            "data_sources": [asdict(source) for source in self.data_sources],
            "preparation": asdict(self.preparation),
            "forward_model": asdict(self.forward_model),
        }
