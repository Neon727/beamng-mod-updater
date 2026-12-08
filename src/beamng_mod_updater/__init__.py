"""beamng-mod-updater: bulk-update BeamNG.drive mods using the Mod Index API."""

from __future__ import annotations

__version__ = "0.1.0"

from beamng_api import AsyncBeamNGClient, BeamNGError, BeamNGNotFoundError, BeamNGRateLimitError

from .updater import get_mod_info, update_mods

__all__ = [
    "AsyncBeamNGClient",
    "BeamNGError",
    "BeamNGNotFoundError",
    "BeamNGRateLimitError",
    "__version__",
    "get_mod_info",
    "update_mods",
]
