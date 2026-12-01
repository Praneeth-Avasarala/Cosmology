"""CAMELS collection listing and selected-file transfer through Globus SDK."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Iterable

from .core import (
    AcquisitionPlan,
    SelectedFile,
    plan_acquisition,
    validate_storage_budget,
)

CAMELS_COLLECTION_ID = "58bdcd24-6590-11ec-9b60-f9dfb1abb183"


@dataclass(frozen=True)
class CamelsRemoteFile:
    path: str
    size_bytes: int
    is_directory: bool = False


def _transfer_client(client_id: str | None = None) -> Any:
    try:
        import globus_sdk
    except ImportError as exc:
        raise RuntimeError("Install the optional dependency with: pip install -e '.[globus]'") from exc
    app_id = client_id or os.getenv("GLOBUS_CLIENT_ID")
    if not app_id:
        raise RuntimeError("Set GLOBUS_CLIENT_ID to a registered Globus Native App client ID")
    # UserApp starts the SDK's interactive user login flow when a transfer
    # operation needs authorization. No login occurs at module import time.
    app = globus_sdk.UserApp("cosmology-workflow-camels", client_id=app_id)
    return globus_sdk.TransferClient(app=app)


def list_camels(path: str = "/", *, client_id: str | None = None) -> tuple[CamelsRemoteFile, ...]:
    """List one CAMELS collection directory after explicit user invocation."""
    client = _transfer_client(client_id)
    entries = client.operation_ls(CAMELS_COLLECTION_ID, path=path)
    return tuple(
        CamelsRemoteFile(
            path=str(item.get("path", "")),
            size_bytes=int(item.get("size", 0)),
            is_directory=item.get("type") == "dir",
        )
        for item in entries
    )


def plan_camels_transfer(
    files: Iterable[CamelsRemoteFile], *, project_root: str,
    destination: str | None = None,
    raw_data_dir: str | Path | None = None,
    processed_data_dir: str | Path | None = None,
) -> AcquisitionPlan:
    """Plan storage for selected files returned by ``list_camels``."""
    selected = tuple(file for file in files if not file.is_directory)
    if not selected:
        raise ValueError("select at least one CAMELS file; directories are not transferred implicitly")
    names = [PurePosixPath(file.path).name for file in selected]
    if len(set(names)) != len(names):
        raise ValueError("selected CAMELS files share a basename; select them separately to avoid overwriting")
    root = PurePosixPath(destination or "~/data/raw/camels")
    planned = tuple(
        SelectedFile(file.path, str(root / PurePosixPath(file.path).name), file.size_bytes)
        for file in selected
    )
    return plan_acquisition(
        source_id="camels",
        files=planned,
        destination=destination or "~/data/raw/camels",
        project_root=project_root,
        raw_data_dir=raw_data_dir,
        processed_data_dir=processed_data_dir,
        notes=("Only explicitly selected files are transferred; directory recursion is disabled.",),
    )


def submit_camels_transfer(
    files: Iterable[CamelsRemoteFile], *, destination_collection_id: str,
    destination_path: str, project_root: str, client_id: str | None = None,
    raw_data_dir: str | Path | None = None,
    processed_data_dir: str | Path | None = None,
) -> dict[str, object]:
    """Submit selected CAMELS files to a user-owned Globus collection.

    The user must configure a Globus Native App client ID and have access to
    both collections. Endpoint activation and any additional consent are
    handled by Globus during transfer submission.
    """
    if not destination_collection_id.strip() or not destination_path.strip():
        raise ValueError("destination_collection_id and destination_path are required")
    selected = tuple(file for file in files if not file.is_directory)
    plan = plan_camels_transfer(
        selected,
        project_root=project_root,
        destination=destination_path,
        raw_data_dir=raw_data_dir,
        processed_data_dir=processed_data_dir,
    )
    validate_storage_budget(plan)
    client = _transfer_client(client_id)
    try:
        import globus_sdk
    except ImportError as exc:  # guarded by _transfer_client; keeps typing local
        raise RuntimeError("Install globus-sdk to transfer CAMELS files") from exc
    request = globus_sdk.TransferData(
        CAMELS_COLLECTION_ID, destination_collection_id,
        label="Cosmology Workflow CAMELS selection",
        verify_checksum=True,
    )
    for file in selected:
        request.add_item(file.path, str(PurePosixPath(destination_path) / PurePosixPath(file.path).name))
    response = client.submit_transfer(request)
    return {
        "source_id": "camels",
        "destination_collection_id": destination_collection_id,
        "destination_path": destination_path,
        "selected_files": [file.path for file in selected],
        "task_id": response["task_id"],
        "submitted": True,
        "acquisition_plan": plan.summary(),
    }


def save_transfer_record(record: dict[str, object], path: str) -> None:
    """Persist the returned task details so users can track the transfer."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as stream:
        json.dump(record, stream, indent=2)
        stream.write("\n")


def get_camels_transfer_status(task_id: str, *, client_id: str | None = None) -> dict[str, object]:
    """Fetch the current Globus task status for a previously saved task ID."""
    if not task_id.strip():
        raise ValueError("task_id must be non-empty")
    client = _transfer_client(client_id)
    return dict(client.get_task(task_id))
