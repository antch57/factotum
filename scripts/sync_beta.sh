#!/usr/bin/env bash
# Bring the remote beta branch up to main without ever forcing; a diverged beta gets an auto-merging pull request.
# usage: sync_beta.sh [remote]   (default: origin)
set -euo pipefail
remote="${1:-origin}"

git fetch --quiet "$remote" "+refs/heads/main:refs/remotes/$remote/main"
if ! git ls-remote --exit-code --heads "$remote" beta >/dev/null 2>&1; then
  echo "Remote branch beta does not exist on $remote; nothing to sync."
  exit 0
fi
git fetch --quiet "$remote" "+refs/heads/beta:refs/remotes/$remote/beta"

main_sha="$(git rev-parse "refs/remotes/$remote/main")"
beta_sha="$(git rev-parse "refs/remotes/$remote/beta")"

if [ "$main_sha" = "$beta_sha" ]; then
  echo "beta is in sync with main ($main_sha)."
  exit 0
fi

if git merge-base --is-ancestor "$beta_sha" "$main_sha"; then
  echo "Fast-forwarding beta to main ($main_sha)."
  # A plain push: git itself refuses anything that is not a fast-forward.
  if ! git push "$remote" "$main_sha:refs/heads/beta"; then
    echo "Push to beta was rejected; not retrying." >&2
    exit 1
  fi
  exit 0
fi

if git merge-base --is-ancestor "$main_sha" "$beta_sha"; then
  echo "beta is ahead of main; nothing to sync."
  exit 0
fi

# merge-tree exits 1 on a conflict; any other non-zero status is an error, not a conflict.
# Capture the status with || so set -e does not end the script.
conflict=false
status=0
git merge-tree --write-tree "$beta_sha" "$main_sha" >/dev/null || status=$?
if [ "$status" -eq 1 ]; then
  conflict=true
elif [ "$status" -ne 0 ]; then
  echo "::error::could not check whether main merges cleanly into beta (git merge-tree exited with status $status)."
  exit 1
fi

existing="$(gh pr list --base beta --head main --state open --json number,isCrossRepository \
  --jq '[.[] | select(.isCrossRepository | not)][0].number // empty')"
if [ -n "$existing" ]; then
  number="$existing"
  echo "beta has diverged from main; sync pull request #$number is already open."
else
  url="$(gh pr create --base beta --head main \
    --title "chore(beta): sync main into beta" \
    --body "beta has diverged from main, so it cannot be fast-forwarded. Merge this pull request with a merge commit (not squash) to bring main into beta.")"
  number="${url##*/}"
  echo "beta has diverged from main; opened sync pull request #$number."
fi

if [ "$conflict" = true ]; then
  echo "::error::main conflicts with beta; resolve sync pull request #$number by hand."
  exit 1
fi

if [ "${SYNC_AUTO_MERGE:-}" = true ]; then
  # Merge commit only, and only once the required checks pass; never squash, never bypass.
  if ! gh pr merge "$number" --auto --merge; then
    echo "::error::could not arm auto-merge for sync pull request #$number (the merge command failed); likely causes: the repository's allow auto-merge setting is off, the pull request is not in a mergeable state, or the token lacks permission."
    exit 1
  fi
  echo "Auto-merge is on for sync pull request #$number (merge commit)."
else
  echo "::warning::auto-merge is off; merge sync pull request #$number with a merge commit."
fi
