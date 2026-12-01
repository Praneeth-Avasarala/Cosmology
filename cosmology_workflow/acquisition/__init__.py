"""Explicit data-source discovery and acquisition helpers.

Optional provider dependencies are imported only when their functions run.
Importing this module never authenticates or contacts a remote service.
"""

from .core import AcquisitionPlan, SelectedFile, plan_acquisition, validate_storage_budget
from .registry import DataSource, get_sources
from .globus_camels import (
    CamelsRemoteFile,
    get_camels_transfer_status,
    list_camels,
    plan_camels_transfer,
    save_transfer_record,
    submit_camels_transfer,
)
from .sparc import download_sparc, plan_sparc_download

__all__ = [
    "AcquisitionPlan",
    "CamelsRemoteFile",
    "DataSource",
    "SelectedFile",
    "download_sparc",
    "get_camels_transfer_status",
    "get_sources",
    "list_camels",
    "plan_acquisition",
    "plan_camels_transfer",
    "plan_sparc_download",
    "save_transfer_record",
    "submit_camels_transfer",
    "validate_storage_budget",
]
