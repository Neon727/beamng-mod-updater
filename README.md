# beamng-mod-updater

Bulk-update your locally stored [BeamNG.drive](https://www.beamng.com/) mods to
 their latest versions using the community-built [BeamNG Mod Index API](https://beamng-api.neondoesstuff.com)
and its Python SDK.

Point the tool at a folder full of mod `.zip` files. For each mod it reads the
embedded `info.json`, finds the matching resource by ID through the API, and
uses the SDK to download the newest build into an output folder. Mods that have
no API entry (or that fail to download) are copied over unchanged, so nothing
is lost. This project no longer scrapes the BeamNG website or implements its
own HTTP/download client.

## Requirements

- Python **3.11+**
- [uv](https://docs.astral.sh/uv/) (recommended) — or any PEP 517 installer

## Install

With [uv](https://docs.astral.sh/uv/):

```bash
# Run it without installing anything globally
uvx --from git+https://github.com/zentixua/beamng-mod-updater beamng-mod-updater --help

# …or install it as a persistent tool
uv tool install git+https://github.com/zentixua/beamng-mod-updater
```

## Usage

```bash
beamng-mod-updater --mods-folder ./mods --output-folder ./updated
```

| Option | Alias | Description |
| --- | --- | --- |
| `--mods-folder` | `-m` | Folder containing the `.zip` mods to update. |
| `--output-folder` | `-o` | Folder where the updated mods are written (created if missing). |
| `--version` | `-V` | Print the version and exit. |

You can also run it as a module: `python -m beamng_mod_updater -m ./mods -o ./updated`.

> [!TIP]
> On Windows the BeamNG mods folder is usually
> `%LOCALAPPDATA%\\BeamNG.drive\\<version>\\mods`. Always update into a separate
> output folder first and verify the results before replacing your originals.

## Development

This project uses [uv](https://docs.astral.sh/uv/) for environment and
dependency management.

```bash
# Create the virtual environment and install everything (incl. dev tools)
uv sync --dev

# Lint, format, and test
uv run ruff check .
uv run ruff format .
uv run pytest
```

## How it works

- `beamng_mod_updater.updater` reads the local mod metadata and calls
  `AsyncBeamNGClient.download_mod()` from the BeamNG Mod Index SDK. Existing
  archives are copied unchanged if an ID is missing or a download fails.
- `beamng_mod_updater.cli` — the `argparse`-based command-line entry point.
- The SDK package is installed directly from the `sdk` subdirectory of the
  [BeamNG-Mod-Index-API repository](https://github.com/Neon727/BeamNG-Mod-Index-API).

## License

[MIT](LICENSE) © Zentix
