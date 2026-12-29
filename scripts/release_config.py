#!/usr/bin/env python3
"""Derive the semantic-release configuration for a release branch."""

from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMITTED = ROOT / ".releaserc.json"
BETA_DROPPED_PLUGINS = ("@semantic-release/changelog", "@semantic-release/git")


def plugin_name(plugin) -> str:
    return plugin if isinstance(plugin, str) else plugin[0]


def build_config(branch: str, base: dict | None = None) -> dict:
    """Return the config for main (unchanged) or beta (tag and prerelease only)."""
    config = copy.deepcopy(base if base is not None else json.loads(COMMITTED.read_text()))
    if branch == "main":
        return config
    if branch == "beta":
        config["plugins"] = [p for p in config["plugins"] if plugin_name(p) not in BETA_DROPPED_PLUGINS]
        return config
    raise ValueError(f"no release configuration for branch: {branch}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--branch", required=True, metavar="NAME")
    parser.add_argument("--output", required=True, metavar="PATH")
    args = parser.parse_args()
    try:
        config = build_config(args.branch)
    except ValueError as error:
        parser.error(str(error))
    Path(args.output).write_text(json.dumps(config, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
