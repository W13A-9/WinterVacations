# WinterVacations

A personal, non-commercial Minecraft Java Edition mod and modpack management utility.

WinterVacations helps inspect exported CurseForge modpack manifests, discover mods, and identify potentially compatible newer releases. This prototype does not download, host, mirror, or redistribute mod files.

## Requirements

- Python 3.10 or newer (standard library only).
- An individually approved CurseForge Core API key for online commands.

Keep the key in the `CURSEFORGE_API_KEY` environment variable. Never commit or share it.

## Usage

```sh
python wintervacations.py inspect manifest.json
python wintervacations.py search "performance" --version 1.21.1 --loader fabric
python wintervacations.py updates manifest.json
```

The inspect command needs no API key. Search queries the official API and prints project links. Updates produces a read-only plan from the first page of available files, filtering by game version, loader, release status and release date. No files are modified. Metadata matching does not guarantee actual runtime compatibility; review dependencies and test in a backup before updating.

## API usage and author rights

The tool is designed for an individual's own modpacks. It uses official endpoints, caches duplicate requests in memory, spaces requests, and stops on API errors. It respects author distribution permissions: no public redistribution or download bypass is implemented. No advertising, subscriptions or monetization are planned. Online functions will be tested against the live API once access is approved.

API reference: https://docs.curseforge.com/rest-api/

## Tests

```sh
python -m unittest discover -s tests
```
