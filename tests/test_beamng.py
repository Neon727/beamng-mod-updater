"""Tests verifying that the updater uses the BeamNG API SDK, not site scraping."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from beamng_api import AsyncBeamNGClient

from beamng_mod_updater.beamng import BeamNG
from beamng_mod_updater.updater import _process_mod


def _make_mod(path: Path, *, files: dict[str, str]) -> Path:
    with zipfile.ZipFile(path, "w") as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return path


def test_beamng_is_the_sdk_async_client() -> None:
    assert BeamNG is AsyncBeamNGClient


async def test_process_mod_downloads_through_sdk(tmp_path: Path) -> None:
    mod = _make_mod(
        tmp_path / "local-mod.zip",
        files={"mod_info/some-mod/info.json": json.dumps({"resource_id": 42})},
    )
    output = tmp_path / "output"
    output.mkdir()
    downloaded = output / "Latest Mod.zip"

    class FakeClient:
        requested_id: int | None = None

        async def download_mod(self, mod_id: int, save_directory: str) -> str:
            self.requested_id = mod_id
            assert save_directory == str(output)
            downloaded.write_bytes(b"new archive")
            return str(downloaded)

    client = FakeClient()
    await _process_mod(client, mod, output)  # type: ignore[arg-type]

    assert client.requested_id == 42
    assert downloaded.read_bytes() == b"new archive"


async def test_get_mod_info_returns_none_without_metadata(tmp_path: Path) -> None:
    from beamng_mod_updater.updater import get_mod_info

    mod = _make_mod(tmp_path / "mod.zip", files={"readme.txt": "hello"})

    assert await get_mod_info(mod) is None
