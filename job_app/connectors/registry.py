"""
Central registry of available connectors.

To plug in a new job board:
  1. Write connectors/yourboard.py with a fetch_jobs(filters) function.
  2. Import it here and add it to SOURCES.
"""
from . import remoteok
from . import weworkremotely
from . import greenhouse
from . import lever

SOURCES = {
    "remoteok": remoteok.fetch_jobs,
    "weworkremotely": weworkremotely.fetch_jobs,
    "greenhouse": greenhouse.fetch_jobs,
    "lever": lever.fetch_jobs,
}
