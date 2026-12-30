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


def formula_targets(version: str, beta_version: str | None = None, stable_version: str | None = None) -> list[str]:
    """Formula files a release version updates.

    A beta updates only the beta formula. A stable release updates the stable formula, and the
    beta formula too unless it already holds a newer version (a hotfix must not roll it back).
    A stable release never selects the stable formula when it already holds a newer version.
    """
    if not SEMVER.fullmatch(version):
        raise ValueError(f"invalid semantic version: {version}")
    if "-beta." in version:
        return ["factotum-beta.rb"]
    targets = ["factotum.rb", "factotum-beta.rb"]
    if beta_version is not None and not version_newer(version, beta_version):
        targets.remove("factotum-beta.rb")
    if stable_version is not None and version_newer(stable_version, version):
        targets.remove("factotum.rb")
    return targets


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


def verify_formula_text(text: str, base: str, version: str, sha256: str, repository: str) -> list[str]:
    """What differs from the release: url, sha256, or formula (any other change to base); empty when it verifies.

    The formula must equal update_formula_text(base, ...) byte for byte, so extra code never passes.
    """
    if not SEMVER.fullmatch(version):
        raise ValueError(f"invalid semantic version: {version}")
    if not SHA256.fullmatch(sha256):
        raise ValueError("sha256 must be 64 lowercase hexadecimal characters")
    url = f"https://github.com/{repository}/releases/download/v{version}/factotum-{version}.tar.gz"
    urls = re.findall(r'(?m)^\s*url "(.*)"$', text)
    hashes = re.findall(r'(?m)^\s*sha256 "(.*)"$', text)
    bad = []
    if urls != [url]:
        bad.append("url")
    if hashes != [sha256]:
        bad.append("sha256")
    if not bad and text != update_formula_text(base, version, sha256, repository):
        bad.append("formula")
    return bad


def check_tap_files(names: list[str], targets: list[str]) -> list[str]:
    """Changed files that are neither a selected target nor Aliases/fct; empty names are an error."""
    if not names:
        raise ValueError("the pull request changes no files")
    allowed = {*targets, "Aliases/fct"}
    return [name for name in names if name not in allowed]


def superseded_branches(branches: list[str], version: str, targets: list[str]) -> list[str]:
    """Open tap branches factotum/v<X> older than version whose channel formula is a target."""
    merged = _precedence(version)
    found = []
    for branch in branches:
        match = re.fullmatch(r"factotum/v(.+)", branch)
        if not match or not SEMVER.fullmatch(match.group(1)):
            continue
        other = match.group(1)
        formula = "factotum-beta.rb" if "-beta." in other else "factotum.rb"
        if formula in targets and _precedence(other) < merged:
            found.append(branch)
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--targets", metavar="VERSION", help="print the formula files to update for VERSION")
    parser.add_argument("--beta-formula", type=Path, help="with --targets: the tap's beta formula, if it exists")
    parser.add_argument("--stable-formula", type=Path, help="with --targets: the tap's stable formula, if it exists")
    parser.add_argument("--formula", type=Path)
    parser.add_argument("--version")
    parser.add_argument("--sha256")
    parser.add_argument("--repository", help="<owner>/<repo> of the release")
    parser.add_argument("--verify", action="store_true", help="check the formula equals the update of --base")
    parser.add_argument("--base", type=Path, help="with --verify: the formula as it is on the tap's main branch")
    parser.add_argument("--check-files", nargs="+", metavar="TARGET",
                        help="read changed file names on stdin; allow only TARGET... and Aliases/fct")
    parser.add_argument("--superseded", nargs="+", metavar="VERSION TARGET",
                        help="read branch names on stdin; print those VERSION supersedes for the TARGETs")
    args = parser.parse_args()
    if args.check_files is not None:
        try:
            unexpected = check_tap_files(sys.stdin.read().split(), args.check_files)
        except ValueError as error:
            parser.error(str(error))
        if unexpected:
            parser.error("unexpected changed files: " + ", ".join(unexpected))
        return 0
    if args.superseded is not None:
        try:
            for branch in superseded_branches(sys.stdin.read().split(), args.superseded[0], args.superseded[1:]):
                print(branch)
        except ValueError as error:
            parser.error(str(error))
        return 0
    if args.targets is not None:
        try:
            beta = args.beta_formula
            beta_version = formula_version(beta.read_text()) if beta is not None and beta.is_file() else None
            stable = args.stable_formula
            stable_version = formula_version(stable.read_text()) if stable is not None and stable.is_file() else None
            targets = formula_targets(args.targets, beta_version, stable_version)
            if "-beta." in args.targets and beta_version is not None and version_newer(beta_version, args.targets):
                targets = []
            held = {"factotum.rb": stable_version, "factotum-beta.rb": beta_version}
            channel = "factotum-beta.rb" if "-beta." in args.targets else "factotum.rb"
            if channel not in targets and held[channel] is not None and version_newer(held[channel], args.targets):
                print(f"{channel} already holds {held[channel]}, newer than {args.targets}; not selecting it",
                      file=sys.stderr)
            if beta is not None and not beta.is_file() and "factotum.rb" in targets:
                targets.remove("factotum-beta.rb")
                print(f"{beta} is missing; skipping factotum-beta.rb", file=sys.stderr)
            if targets:
                print("\n".join(targets))
        except ValueError as error:
            parser.error(str(error))
        return 0
    for name in ("formula", "version", "sha256", "repository"):
        if getattr(args, name) is None:
            parser.error(f"--{name} is required unless --targets is given")
    formula = args.formula
    if args.verify:
        if args.base is None:
            parser.error("--base is required with --verify")
        try:
            bad = verify_formula_text(formula.read_text(), args.base.read_text(), args.version, args.sha256, args.repository)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        if bad:
            parser.error(f"{formula}: does not match the release: {', '.join(bad)}")
        return 0
    formula.write_text(update_formula_text(formula.read_text(), args.version, args.sha256, args.repository))
    print(formula)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
