"""Command-line entry point for beamng-mod-updater."""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

from . import __version__
from .updater import update_mods


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="beamng-mod-updater",
        description="Update locally stored BeamNG.drive mods to their latest "
        "versions from the official repository.",
    )
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument(
        "-m",
        "--mods-folder",
        type=Path,
        required=True,
        help="Folder containing the .zip mods to update.",
    )
    parser.add_argument(
        "-o",
        "--output-folder",
        type=Path,
        required=True,
        help="Folder where the updated mods will be written.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = _parse_args(argv)

    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    asyncio.run(update_mods(args.mods_folder, args.output_folder))


if __name__ == "__main__":
    main()
