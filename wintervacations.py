#!/usr/bin/env python3
"""Read-only Minecraft modpack assistant. Requires Python 3.10+."""
import argparse
import json
import os
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE_URL = "https://api.curseforge.com/v1"
LOADERS = {"forge": 1, "fabric": 4, "quilt": 5, "neoforge": 6}


class CurseForge:
    def __init__(self, key):
        if not key:
            raise ValueError("Set CURSEFORGE_API_KEY to your approved API key.")
        self.key = key
        self.last = 0.0
        self.cache = {}

    def get(self, path, **params):
        query = urlencode({k: v for k, v in params.items() if v is not None})
        url = BASE_URL + path + ("?" + query if query else "")
        if url in self.cache:
            return self.cache[url]
        time.sleep(max(0.0, 0.5 - (time.monotonic() - self.last)))
        self.last = time.monotonic()
        req = Request(url, headers={"Accept": "application/json", "x-api-key": self.key})
        try:
            with urlopen(req, timeout=20) as response:
                data = json.load(response)["data"]
        except HTTPError as exc:
            raise RuntimeError(f"CurseForge returned HTTP {exc.code}; check access or retry later.") from None
        except URLError:
            raise RuntimeError("Unable to reach CurseForge.") from None
        self.cache[url] = data
        return data


def load_manifest(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    minecraft = data.get("minecraft", {})
    version = minecraft.get("version")
    loaders = minecraft.get("modLoaders", [])
    primary = next((x for x in loaders if x.get("primary")), loaders[0] if loaders else {})
    loader = str(primary.get("id", "")).split("-")[0].lower()
    files = data.get("files", [])
    if not version or not isinstance(files, list):
        raise ValueError("Expected a CurseForge Minecraft manifest.json.")
    return version, loader, [(int(x["projectID"]), int(x["fileID"])) for x in files]


def compatible(files, version, loader):
    """Filter candidates using metadata; this is not a runtime compatibility guarantee."""
    required = loader.casefold()
    return [f for f in files if version in f.get("gameVersions", [])
            and (not required or required in {str(x).casefold() for x in f.get("gameVersions", [])})]


def update_plan(client, path):
    version, loader, entries = load_manifest(path)
    if loader not in LOADERS:
        raise ValueError("Unsupported or missing loader; expected Forge, Fabric, Quilt, or NeoForge.")
    for project, installed in entries:
        current = client.get(f"/mods/{project}/files/{installed}")
        files = client.get(f"/mods/{project}/files", gameVersion=version,
                           modLoaderType=LOADERS[loader], pageSize=50)
        candidates = [f for f in compatible(files, version, loader)
                      if f.get("releaseType") == 1 and f.get("fileDate")
                      and f["fileDate"] > current.get("fileDate", "")]
        latest = max(candidates, key=lambda x: x["fileDate"], default=None)
        if latest:
            print(f"{project}: {current.get('fileName', installed)} -> {latest.get('fileName', latest['id'])}")
        else:
            print(f"{project}: no newer matching release in first 50 results")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    inspect = sub.add_parser("inspect", help="View an exported modpack manifest offline")
    inspect.add_argument("manifest")
    search = sub.add_parser("search", help="Search Minecraft mods by name")
    search.add_argument("query")
    search.add_argument("--version")
    search.add_argument("--loader", choices=LOADERS)
    plan = sub.add_parser("updates", help="List possible newer releases for a modpack")
    plan.add_argument("manifest")
    args = parser.parse_args()
    try:
        if args.command == "inspect":
            version, loader, entries = load_manifest(args.manifest)
            print(f"Minecraft {version}; loader: {loader or 'unspecified'}; projects: {len(entries)}")
            for project, file in entries:
                print(f"Project {project}, file {file}")
            return 0
        api = CurseForge(os.getenv("CURSEFORGE_API_KEY"))
        if args.command == "search":
            mods = api.get("/mods/search", gameId=432, classId=6,
                           searchFilter=args.query, gameVersion=args.version,
                           modLoaderType=LOADERS.get(args.loader), pageSize=20)
            for mod in mods:
                print(f"{mod['id']}: {mod['name']} — {mod.get('links', {}).get('websiteUrl', '')}")
        else:
            update_plan(api, args.manifest)
        return 0
    except (ValueError, KeyError, TypeError, OSError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
