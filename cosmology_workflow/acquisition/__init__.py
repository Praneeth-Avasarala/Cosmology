"""Explicit data-source discovery and acquisition helpers.

Optional provider dependencies are imported only when their functions run.
Importing this module never authenticates or contacts a remote service.
"""

from .catalog import DataSource, get_sources
from .core import AcquisitionPlan, PlannedFile, preflight

__all__ = ["AcquisitionPlan", "DataSource", "PlannedFile", "get_sources", "preflight"]
