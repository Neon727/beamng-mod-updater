"""beamng-mod-updater: bulk-update BeamNG.drive mods from the official repository."""

from __future__ import annotations

__version__ = "0.1.0"

from .beamng import BeamNG, DownloadResponse
from .updater import get_mod_info, update_mods

__all__ = ["BeamNG", "DownloadResponse", "__version__", "get_mod_info", "update_mods"]
