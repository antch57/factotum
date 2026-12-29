#!/usr/bin/env bash
# Print the vMAJOR.MINOR.PATCH or vMAJOR.MINOR.PATCH-beta.N tag that is new since the tag list in $1 and points at HEAD.
# Prints nothing when this run published no release.
set -euo pipefail
before="${1:?usage: new_release_tag.sh <file listing the tags that existed before the release>}"
comm -13 <(sort "$before") <(git tag --points-at HEAD | sort) \
  | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+(-beta\.(0|[1-9][0-9]*))?$' | sort -V | tail -n 1 || true
