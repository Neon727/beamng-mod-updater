"""Tests for the mod-info extraction logic."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from beamng_mod_updater.updater import get_mod_info


def _make_mod(path: Path, *, files: dict[str, str]) -> Path:
    with zipfile.ZipFile(path, "w") as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return path


async def test_get_mod_info_reads_resource_id(tmp_path: Path) -> None:
    mod = _make_mod(
        tmp_path / "mod.zip",
        files={"mod_info/some-mod/info.json": json.dumps({"resource_id": 42})},
    )

    info = await get_mod_info(mod)

    assert info == {"resource_id": 42}


async def test_get_mod_info_returns_none_without_metadata(tmp_path: Path) -> None:
    mod = _make_mod(tmp_path / "mod.zip", files={"readme.txt": "hello"})

    assert await get_mod_info(mod) is None
