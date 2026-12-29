#!/usr/bin/env python3
"""Update a Homebrew formula to a released Factotum archive."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

SHA256 = re.compile(r"[0-9a-f]{64}\Z")
SEMVER = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:-beta\.(?:0|[1-9]\d*))?\Z")


def formula_targets(version: str) -> list[str]:
    """Formula files a release version updates: beta only, or stable plus beta."""
    if not SEMVER.fullmatch(version):
        raise ValueError(f"invalid semantic version: {version}")
    if "-beta." in version:
        return ["factotum@beta.rb"]
    return ["factotum.rb", "factotum@beta.rb"]


def update_formula_text(text: str, version: str, sha256: str, repository: str) -> str:
    if not SEMVER.fullmatch(version):
        raise ValueError(f"invalid semantic version: {version}")
    if not SHA256.fullmatch(sha256):
        raise ValueError("sha256 must be 64 lowercase hexadecimal characters")
    url = f"https://github.com/{repository}/releases/download/v{version}/factotum-{version}.tar.gz"
    updated, urls = re.subn(r'(?m)^(\s*url )".*"$', rf'\1"{url}"', text, count=1)
    updated, hashes = re.subn(r'(?m)^(\s*sha256 )".*"$', rf'\1"{sha256}"', updated, count=1)
    updated, homes = re.subn(r'(?m)^(\s*homepage )".*"$', rf'\1"https://github.com/{repository}"', updated, count=1)
    if urls != 1 or hashes != 1 or homes != 1:
        raise ValueError("formula must contain exactly one url, sha256 and homepage declaration")
    return updated


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--targets", metavar="VERSION", help="print the formula files to update for VERSION")
    parser.add_argument("--formula", type=Path)
    parser.add_argument("--version")
    parser.add_argument("--sha256")
    parser.add_argument("--repository", help="<owner>/<repo> of the release")
    args = parser.parse_args()
    if args.targets is not None:
        try:
            print("\n".join(formula_targets(args.targets)))
        except ValueError as error:
            parser.error(str(error))
        return 0
    for name in ("formula", "version", "sha256", "repository"):
        if getattr(args, name) is None:
            parser.error(f"--{name} is required unless --targets is given")
    formula = args.formula
    formula.write_text(update_formula_text(formula.read_text(), args.version, args.sha256, args.repository))
    print(formula)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
