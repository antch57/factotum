#!/usr/bin/env python3
"""Write one semantic version into VERSION and both plugin manifests."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION_FILES = (
    ROOT / "VERSION",
    ROOT / ".claude-plugin" / "plugin.json",
    ROOT / ".claude-plugin" / "marketplace.json",
)
SEMVER = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:-beta\.(?:0|[1-9]\d*))?\Z")


def package_version() -> str:
    """Return the version the three files agree on, or raise."""
    versions = []
    for path in VERSION_FILES:
        if path.name == "VERSION":
            value = path.read_text().strip()
        else:
            data = json.loads(path.read_text())
            if path.name == "marketplace.json":
                value = data["metadata"]["version"] if "metadata" in data else data["plugins"][0]["version"]
            else:
                value = data["version"]
        versions.append(value)
    if len(set(versions)) != 1 or not SEMVER.fullmatch(versions[0]):
        raise ValueError(f"package metadata has inconsistent or invalid versions: {versions}")
    return versions[0]


def update_metadata(version: str) -> None:
    """Write the version into VERSION and both plugin manifests."""
    for path in VERSION_FILES:
        if path.name == "VERSION":
            path.write_text(version + "\n")
            continue
        data = json.loads(path.read_text())
        if path.name == "marketplace.json":
            if "metadata" in data:
                data["metadata"]["version"] = version
            else:
                data["plugins"][0]["version"] = version
        else:
            data["version"] = version
        path.write_text(json.dumps(data, indent=2) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--set", dest="version", required=True, metavar="VERSION")
    args = parser.parse_args()
    if not SEMVER.fullmatch(args.version):
        parser.error(f"invalid semantic version: {args.version}")
    update_metadata(args.version)
    print(args.version)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
