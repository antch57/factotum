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


def versioned_class_name(version: str) -> str:
    """Homebrew's Formulary.class_s for factotum@<version>."""
    if not SEMVER.fullmatch(version):
        raise ValueError(f"invalid semantic version: {version}")
    klass = f"factotum@{version}".capitalize()
    klass = re.sub(r"[-_.\s]([a-zA-Z0-9])", lambda match: match.group(1).upper(), klass)
    return re.sub(r"(.)@(\d)", r"\1AT\2", klass)


def versioned_formula_text(base: str, version: str, sha256: str, repository: str) -> str:
    """The keg-only factotum@<version> formula built from a channel formula."""
    text = update_formula_text(base, version, sha256, repository)
    text, classes = re.subn(r"(?m)^class \w+ < Formula$", f"class {versioned_class_name(version)} < Formula", text)
    if classes != 1:
        raise ValueError("formula must contain exactly one class declaration")
    lines = text.split("\n")
    out, seen = [], False
    for line in lines:
        if re.match(r"\s*conflicts_with\b", line):
            if line.rstrip().endswith(","):
                raise ValueError("conflicts_with must be on one line")
            if not seen:
                out.append("  keg_only :versioned_formula")
                seen = True
            continue
        out.append(line)
    if not seen:
        raise ValueError("formula must contain a conflicts_with line")
    return "\n".join(out)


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


def verify_versioned_text(text: str, base: str, version: str, sha256: str, repository: str) -> list[str]:
    """What differs from the release: url, sha256, or formula (not versioned_formula_text byte for byte)."""
    expected = versioned_formula_text(base, version, sha256, repository)
    url = f"https://github.com/{repository}/releases/download/v{version}/factotum-{version}.tar.gz"
    bad = []
    if re.findall(r'(?m)^\s*url "(.*)"$', text) != [url]:
        bad.append("url")
    if re.findall(r'(?m)^\s*sha256 "(.*)"$', text) != [sha256]:
        bad.append("sha256")
    if not bad and text != expected:
        bad.append("formula")
    return bad


def check_tap_files(names: list[str], targets: list[str]) -> list[str]:
    """Changed files not in targets (formula or alias paths) and not Aliases/fct; empty names are an error."""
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


def missing_versions(version: str, sha256: str, tap: Path, lines: list[str]) -> tuple[list[str], list[str]]:
    """Lines `<version>:<sha256>` for releases whose factotum@<version>.rb is not in tap, and warnings.

    The current release comes first with its computed checksum; `lines` are `<tag> [sha256:<digest>]`.
    """
    if not SEMVER.fullmatch(version):
        raise ValueError(f"invalid semantic version: {version}")
    if not SHA256.fullmatch(sha256):
        raise ValueError("invalid sha256 checksum")
    found = [(version, sha256)]
    seen = {version}
    warnings = []
    for line in lines:
        parts = line.split()
        if not parts:
            continue
        match = re.fullmatch(r"v(.+)", parts[0])
        if not match or not SEMVER.fullmatch(match.group(1)) or match.group(1) in seen:
            continue
        seen.add(match.group(1))
        digest = parts[1].removeprefix("sha256:") if len(parts) > 1 else ""
        if not SHA256.fullmatch(digest):
            warnings.append(f"{parts[0]} has no usable sha256 digest; skipping it")
            continue
        found.append((match.group(1), digest))
    return [f"{v}:{d}" for v, d in found if not (tap / f"factotum@{v}.rb").exists()], warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--targets", metavar="VERSION", help="print the formula files to update for VERSION")
    parser.add_argument("--beta-formula", type=Path, help="with --targets: the tap's beta formula, if it exists")
    parser.add_argument("--stable-formula", type=Path, help="with --targets: the tap's stable formula, if it exists")
    parser.add_argument("--formula", type=Path)
    parser.add_argument("--version")
    parser.add_argument("--sha256")
    parser.add_argument("--repository", help="GitHub repository of the release, such as antch57/factotum")
    parser.add_argument("--verify", action="store_true", help="check the formula equals the update of --base")
    parser.add_argument("--base", type=Path, help="with --verify: the formula as it is on the tap's main branch")
    parser.add_argument("--versioned", action="store_true",
                        help="write factotum@VERSION.rb at --formula from the channel formula --base, once only")
    parser.add_argument("--missing-versions", nargs=2, metavar=("VERSION", "SHA256"),
                        help="read `<tag> sha256:<digest>` lines on stdin; print `<version>:<sha256>` for each "
                             "release missing from --tap")
    parser.add_argument("--tap", type=Path, help="with --missing-versions: the tap folder holding the formulae")
    parser.add_argument("--check-files", nargs="+", metavar="TARGET",
                        help="read changed file names on stdin; allow only the paths given as TARGET "
                             "(formulae, versioned formulae, aliases) plus Aliases/fct, which is always allowed")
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
    if args.missing_versions is not None:
        if args.tap is None:
            parser.error("--tap is required with --missing-versions")
        try:
            found, warnings = missing_versions(*args.missing_versions, args.tap, sys.stdin.read().splitlines())
        except ValueError as error:
            parser.error(str(error))
        for warning in warnings:
            print(warning, file=sys.stderr)
        if found:
            print("\n".join(found))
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
            parser.error(f"--{name} is required")
    formula = args.formula
    if args.verify and args.versioned:
        if args.base is None:
            parser.error("--base is required with --verify")
        if formula.name != f"factotum@{args.version}.rb":
            parser.error(f"{formula}: name must be factotum@{args.version}.rb")
        try:
            bad = verify_versioned_text(formula.read_text(), args.base.read_text(), args.version, args.sha256,
                                        args.repository)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        if bad:
            parser.error(f"{formula}: does not match the release: {', '.join(bad)}")
        return 0
    if args.versioned:
        if args.base is None:
            parser.error("--base is required with --versioned")
        if formula.name != f"factotum@{args.version}.rb":
            parser.error(f"{formula}: name must be factotum@{args.version}.rb")
        try:
            text = versioned_formula_text(args.base.read_text(), args.version, args.sha256, args.repository)
            if formula.exists():
                if formula.read_text() != text:
                    parser.error(f"{formula}: already exists with different content")
                return 0
        except (OSError, ValueError) as error:
            parser.error(str(error))
        formula.write_text(text)
        print(formula)
        return 0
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
