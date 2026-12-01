"""Compose normalized measurements, a forward model, and grid inference."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Mapping, Sequence

from cosmology_workflow.data.data_models import MeasurementSet
from cosmology_workflow.inference.grid import GridPosterior, run_grid_inference
from cosmology_workflow.workflows.provenance import RunProvenance


ForwardModel = Callable[[tuple[float, ...]], Sequence[float]]


@dataclass(frozen=True)
class GridWorkflowRun:
    """Inference result and the files written for one grid-analysis run."""

    posterior: GridPosterior
    posterior_path: Path
    record_path: Path


def run_grid_analysis(
    measurements: MeasurementSet,
    forward_model: ForwardModel,
    parameter_grid: Mapping[str, Sequence[float]],
    *,
    run_id: str,
    provenance: RunProvenance,
    output_dir: str | Path,
    metadata: Mapping[str, str] | None = None,
    workflow_configuration: Mapping[str, object] | None = None,
) -> GridWorkflowRun:
    """Run grid inference and save its posterior plus a reproducibility record.

    Data reading and scientific preparation happen before this function. The
    caller supplies normalized measurements, a replaceable forward model, and
    structured provenance; this function coordinates inference and records the
    effective inputs and result summary.
    """
    if not run_id.strip():
        raise ValueError("run_id must be non-empty")

    posterior = run_grid_inference(measurements, forward_model, parameter_grid)
    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    posterior_path = target / "posterior.json"
    record_path = target / "run_record.json"

    posterior_data = {
        "parameter_names": list(posterior.parameter_names),
        "parameter_points": [list(point) for point in posterior.parameter_points],
        "log_likelihoods": list(posterior.log_likelihoods),
        "probabilities": list(posterior.probabilities),
        "posterior_means": {
            name: posterior.mean(name) for name in posterior.parameter_names
        },
        "maximum_posterior_point": posterior.maximum_posterior_point(),
    }
    posterior_bytes = (
        json.dumps(posterior_data, indent=2, allow_nan=False) + "\n"
    ).encode("utf-8")
    _write_bytes(posterior_path, posterior_bytes)

    run_record = {
        "workflow": "grid-analysis-v1",
        "run_id": run_id,
        "status": "completed",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "measurement_set": {
            "observable": measurements.observable,
            "values": list(measurements.values),
            "standard_deviations": list(measurements.standard_deviations),
            "unit": measurements.unit,
            "source": measurements.source,
            "metadata": dict(measurements.metadata),
        },
        "provenance": provenance.to_dict(),
        "inference": {
            "component_id": "cosmology_workflow.inference.grid.run_grid_inference",
            "version": None,
            "configuration": {
                "prior": "uniform over evenly spaced Cartesian grid",
                "likelihood": "independent diagonal Gaussian",
            },
        },
        "parameter_grid": {
            name: [float(value) for value in values]
            for name, values in parameter_grid.items()
        },
        "result_summary": {
            "posterior_means": posterior_data["posterior_means"],
            "maximum_posterior_point": posterior_data["maximum_posterior_point"],
        },
        "metadata": dict(metadata or {}),
        "workflow_configuration": dict(workflow_configuration or {}),
        "artifacts": {
            posterior_path.name: {
                "bytes": len(posterior_bytes),
                "sha256": hashlib.sha256(posterior_bytes).hexdigest(),
            }
        },
    }
    record_bytes = (json.dumps(run_record, indent=2, allow_nan=False) + "\n").encode("utf-8")
    _write_bytes(record_path, record_bytes)
    return GridWorkflowRun(posterior, posterior_path, record_path)


def _write_bytes(path: Path, content: bytes) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(content)
    temporary.replace(path)
