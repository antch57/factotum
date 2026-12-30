#!/usr/bin/env python3
"""Update a Homebrew formula to a released Factotum archive."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SHA256 = re.compile(r"[0-9a-f]{64}\Z")
SEMVER = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:-beta\.(?:0|[1-9]\d*))?\Z")


def _precedence(version: str) -> tuple[int, int, int, int, int]:
    """Sort key: a prerelease sorts below its own release and above any lower release."""
    if not SEMVER.fullmatch(version):
        raise ValueError(f"invalid semantic version: {version}")
    core, _, beta = version.partition("-beta.")
    major, minor, patch = (int(part) for part in core.split("."))
    return (major, minor, patch, 0 if beta else 1, int(beta or 0))


def version_newer(version: str, other: str) -> bool:
    """True when version has higher semantic precedence than other."""
    return _precedence(version) > _precedence(other)


def formula_version(text: str) -> str:
    """The release version named by the formula's archive url."""
    match = re.search(r'(?m)^\s*url ".*/releases/download/v([^/"]+)/factotum-[^/"]+\.tar\.gz"$', text)
    if not match or not SEMVER.fullmatch(match.group(1)):
        raise ValueError("formula url does not name a release version")
    return match.group(1)


def formula_targets(version: str, beta_version: str | None = None) -> list[str]:
    """Formula files a release version updates.

    A beta updates only the beta formula. A stable release updates the stable formula, and the
    beta formula too unless it already holds a newer version (a hotfix must not roll it back).
    """
    if not SEMVER.fullmatch(version):
        raise ValueError(f"invalid semantic version: {version}")
    if "-beta." in version:
        return ["factotum-beta.rb"]
    if beta_version is not None and not version_newer(version, beta_version):
        return ["factotum.rb"]
    return ["factotum.rb", "factotum-beta.rb"]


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
    parser.add_argument("--beta-formula", type=Path, help="with --targets: the tap's beta formula, if it exists")
    parser.add_argument("--formula", type=Path)
    parser.add_argument("--version")
    parser.add_argument("--sha256")
    parser.add_argument("--repository", help="<owner>/<repo> of the release")
    args = parser.parse_args()
    if args.targets is not None:
        try:
            beta = args.beta_formula
            beta_version = formula_version(beta.read_text()) if beta is not None and beta.is_file() else None
            targets = formula_targets(args.targets, beta_version)
            if beta is not None and not beta.is_file() and "factotum.rb" in targets:
                targets.remove("factotum-beta.rb")
                print(f"{beta} is missing; skipping factotum-beta.rb", file=sys.stderr)
            print("\n".join(targets))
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
