#!/usr/bin/env python3
"""Write one semantic version into VERSION."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION_FILES = (
    ROOT / "VERSION",
)
SEMVER = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:-beta\.(?:0|[1-9]\d*))?\Z")


def package_version() -> str:
    """Return the version the version files agree on, or raise."""
    versions = [path.read_text().strip() for path in VERSION_FILES]
    if len(set(versions)) != 1 or not SEMVER.fullmatch(versions[0]):
        raise ValueError(f"package metadata has inconsistent or invalid versions: {versions}")
    return versions[0]


def update_metadata(version: str) -> None:
    """Write the version into VERSION."""
    for path in VERSION_FILES:
        path.write_text(version + "\n")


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
