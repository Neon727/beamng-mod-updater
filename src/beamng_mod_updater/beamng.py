"""SDK-backed client compatibility exports; no website scraping is used."""

from beamng_api import AsyncBeamNGClient

# Retain the former name as a short-term compatibility alias.
BeamNG = AsyncBeamNGClient

__all__ = ["AsyncBeamNGClient", "BeamNG"]
