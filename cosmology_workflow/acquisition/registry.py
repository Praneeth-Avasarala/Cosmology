"""Small registry of documented and automated data sources."""

from dataclasses import dataclass
from typing import Literal

DataKind = Literal["simulation", "observation"]


@dataclass(frozen=True)
class DataSource:
    id: str
    name: str
    kind: DataKind
    description: str
    access: str
    url: str
    support: str


_SOURCES = (
    DataSource(
        "camels", "CAMELS", "simulation",
        "Cosmological hydrodynamical and dark-matter-only simulation suites.",
        "Globus; selected products also have HTTPS mirrors.",
        "https://camels.readthedocs.io/en/latest/data_access.html",
        "implemented; credential test pending",
    ),
    DataSource(
        "illustristng", "IllustrisTNG", "simulation",
        "Cosmological galaxy-formation simulation data.", "Project web/API access.",
        "https://www.tng-project.org/data/docs/api/", "documented",
    ),
    DataSource(
        "eagle", "EAGLE", "simulation", "Cosmological hydrodynamical simulations.",
        "Public database and project access.", "https://eagle-wow.github.io/", "documented",
    ),
    DataSource(
        "simba", "SIMBA", "simulation", "Cosmological hydrodynamical simulations.",
        "Project data portal.", "https://simba.roe.ac.uk/", "documented",
    ),
    DataSource(
        "millenniumtng", "MillenniumTNG", "simulation",
        "Large-volume cosmological simulations.", "Project data access.",
        "https://millenniumtng.com/", "documented",
    ),
    DataSource(
        "sparc", "SPARC", "observation",
        "Nearby disk galaxy properties and rotation-curve mass models.",
        "Astroquery VizieR or official files.",
        "https://cdsarc.cds.unistra.fr/viz-bin/cat/J/AJ/152/157", "implemented",
    ),
    DataSource(
        "mast", "MAST", "observation", "Space-telescope mission observations and catalogs.",
        "Astroquery MAST and archive APIs.", "https://archive.stsci.edu/", "documented",
    ),
    DataSource(
        "gaia", "Gaia Archive", "observation", "Gaia astrometry and photometry.",
        "ESA archive query interface.", "https://gea.esac.esa.int/archive/", "documented",
    ),
    DataSource(
        "sdss", "SDSS", "observation", "Imaging and spectroscopic survey data.",
        "SkyServer SQL and APIs.", "https://skyserver.sdss.org/dr18/", "documented",
    ),
    DataSource(
        "noirlab-datalab", "NOIRLab Astro Data Lab", "observation",
        "Public survey catalogs and imaging products.", "Data Lab services.",
        "https://datalab.noirlab.edu/", "documented",
    ),
)


def get_sources(kind: DataKind | None = None) -> tuple[DataSource, ...]:
    """Return the curated source registry, optionally filtered by data kind."""
    if kind is not None and kind not in ("simulation", "observation"):
        raise ValueError("kind must be 'simulation', 'observation', or None")
    return tuple(source for source in _SOURCES if kind is None or source.kind == kind)
