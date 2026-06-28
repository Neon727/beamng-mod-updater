"""Core workflow: read local mods, fetch their latest versions, write the output."""

from __future__ import annotations

import asyncio
import json
import zipfile
from pathlib import Path
from typing import Any

import aiofiles
from curl_cffi.requests.exceptions import HTTPError

from .beamng import BeamNG


async def get_mod_info(mod_path: Path) -> dict[str, Any] | None:
    """Return the BeamNG resource metadata embedded in a mod zip, if any."""

    def _read() -> dict[str, Any] | None:
        with zipfile.ZipFile(mod_path) as archive:
            for name in archive.namelist():
                if name.startswith("mod_info/") and name.endswith("/info.json"):
                    with archive.open(name) as info_file:
                        return json.load(info_file)
        return None

    return await asyncio.to_thread(_read)


async def _copy_file(mod_path: Path, output_folder: Path) -> None:
    """Copy a mod into the output folder unchanged (fallback path)."""
    destination = output_folder / mod_path.name
    try:
        async with aiofiles.open(mod_path, "rb") as source:
            content = await source.read()
        async with aiofiles.open(destination, "wb") as target:
            await target.write(content)
    except OSError as exc:
        print(f"Error copying {mod_path.name}: {exc}")
    else:
        print(f"Copied {mod_path.name} unchanged")


async def _process_mod(beamng: BeamNG, mod_path: Path, output_folder: Path) -> None:
    mod_info = await get_mod_info(mod_path)
    resource_id = mod_info.get("resource_id") if mod_info else None

    if resource_id is None:
        print(f"No repository found for {mod_path.name}; copying the existing file")
        await _copy_file(mod_path, output_folder)
        return

    print(f"Updating {mod_path.name} (resource {resource_id})...")
    try:
        download = await beamng.resources.get(resource_id).download()
        async with aiofiles.open(output_folder / download.filename, "wb") as target:
            async for chunk in download.content:
                await target.write(chunk)
    except HTTPError as exc:
        print(f"Failed to update {mod_path.name}: {exc}. Keeping the existing file")
        await _copy_file(mod_path, output_folder)
    else:
        print(f"Saved latest {mod_path.name} as {download.filename}")


async def update_mods(mods_folder: Path, output_folder: Path) -> None:
    """Update every ``*.zip`` mod in ``mods_folder`` into ``output_folder``."""
    await asyncio.to_thread(output_folder.mkdir, parents=True, exist_ok=True)
    mod_paths = await asyncio.to_thread(lambda: sorted(mods_folder.glob("*.zip")))

    async with BeamNG() as beamng:
        for mod_path in mod_paths:
            await _process_mod(beamng, mod_path, output_folder)
