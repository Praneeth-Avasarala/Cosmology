"""Load user-editable workflow paths from a TOML configuration file."""

from __future__ import annotations

import hashlib
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping


_DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "configs" / "paths.toml"
_PATH_KEYS = (
    "raw_data",
    "camels_catalogs",
    "sparc_tables",
    "processed_data",
    "real_data_runs",
    "synthetic_runs",
)


@dataclass(frozen=True)
class ExperimentPaths:
    """Resolved paths for one experiment, plus the source configuration."""

    config_file: Path
    config_sha256: str
    project_root: Path
    raw_data: Path
    camels_catalogs: Path
    sparc_tables: Path
    processed_data: Path
    real_data_runs: Path
    synthetic_runs: Path

    def to_dict(self) -> dict[str, object]:
        """Return JSON-ready configuration provenance for a run record."""
        return {
            "config_file": str(self.config_file),
            "config_sha256": self.config_sha256,
            "resolved_paths": {
                "project_root": str(self.project_root),
                "raw_data": str(self.raw_data),
                "camels_catalogs": str(self.camels_catalogs),
                "sparc_tables": str(self.sparc_tables),
                "processed_data": str(self.processed_data),
                "real_data_runs": str(self.real_data_runs),
                "synthetic_runs": str(self.synthetic_runs),
            },
        }


def load_path_config(config_file: str | Path | None = None) -> ExperimentPaths:
    """Load TOML paths, resolving relative paths against ``project_root``.

    ``project_root`` itself is resolved relative to the configuration file.
    With no argument, the repository's ``configs/paths.toml`` is used.
    """
    config_path = Path(config_file) if config_file is not None else _DEFAULT_CONFIG
    config_path = config_path.expanduser().resolve()
    content = config_path.read_bytes()
    try:
        document = tomllib.loads(content.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise ValueError(f"invalid TOML path configuration: {config_path}") from exc

    path_values = document.get("paths")
    if not isinstance(path_values, Mapping):
        raise ValueError("path configuration must contain a [paths] table")
    missing = [key for key in ("project_root", *_PATH_KEYS) if key not in path_values]
    if missing:
        raise ValueError(f"path configuration is missing: {', '.join(missing)}")

    project_root_value = _configured_path(path_values["project_root"], "project_root")
    project_root = (
        project_root_value
        if project_root_value.is_absolute()
        else (config_path.parent / project_root_value).resolve()
    )
    resolved: dict[str, Path] = {}
    for key in _PATH_KEYS:
        value = _configured_path(path_values[key], key)
        resolved[key] = value if value.is_absolute() else (project_root / value).resolve()

    return ExperimentPaths(
        config_file=config_path,
        config_sha256=hashlib.sha256(content).hexdigest(),
        project_root=project_root,
        **resolved,
    )


def _configured_path(value: object, key: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"paths.{key} must be a non-empty string")
    return Path(value).expanduser()
