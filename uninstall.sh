#!/usr/bin/env bash
# Remove Factotum's launcher link.
#
# This never removes Homebrew packages, client profiles, workspaces, or state.
# It also removes an old AgentDeck Copilot hook file, and no other Copilot file.
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: bash uninstall.sh [--prefix DIR]

  --prefix DIR  Launcher directory (default: ~/bin).
EOF
}

prefix="${HOME}/bin"
while [ "$#" -gt 0 ]; do
  case "$1" in
    --prefix)
      [ "$#" -ge 2 ] || { echo "uninstall.sh: --prefix needs a directory" >&2; exit 2; }
      prefix="$2"
      shift
      ;;
    -h|--help) usage; exit 0 ;;
    *) echo "uninstall.sh: unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
  shift
done

repo_dir="$(cd "$(dirname "$0")" && pwd -P)"
launcher="$repo_dir/bin/factotum"
link="$prefix/factotum"

if [ -L "$link" ] && [ "$(readlink "$link")" = "$launcher" ]; then
  rm "$link"
  echo "Removed launcher: $link"
elif [ -e "$link" ] || [ -L "$link" ]; then
  echo "Refusing to remove unrelated file: $link" >&2
  exit 1
else
  echo "Launcher not present: $link"
fi

# Old AgentDeck versions wrote a Copilot hook file. Remove it only when it is a
# regular file that is AgentDeck's.
old_hook="${COPILOT_HOME:-$HOME/.copilot}/hooks/agentdeck.json"
if [ -f "$old_hook" ] && [ ! -L "$old_hook" ] \
  && grep -q 'agentdeck\.py' "$old_hook" && grep -q 'hook-auto' "$old_hook"; then
  rm "$old_hook"
  echo "Removed old Copilot hook: $old_hook"
fi

echo "Factotum launcher uninstalled."
echo "The checkout, client profiles, client state, and shared dependencies were kept."
