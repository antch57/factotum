#!/usr/bin/env bash
# Apply the main and beta branch rulesets designed in beta-release-channel.
# NOT run by the build. Run it only with the maintainer's go, after the remote
# beta branch exists and RELEASE_TOKEN (an admin's token) is set as a secret.
#
#   bash scripts/branch-protection.sh <owner>/<repo>
#
# Idempotent: updates the ruleset with the same name, otherwise creates it. If
# several rulesets share a name it stops and lists their ids (fix it by hand).
# Bypass: the Repository admin role (actor_id 5), mode "always". RELEASE_TOKEN is
# the owner's token, so release-commit pushes to main and the beta fast-forward
# from sync-beta.yml bypass these rules. Tags are not covered by branch rulesets.
# After applying, the resulting bypass_actors are printed: check that actor_id 5
# really is the Repository admin role in your repository.
set -euo pipefail
repo="${1:?usage: branch-protection.sh <owner>/<repo>}"

ruleset() {
  local name="$1" methods="$2"
  cat <<JSON
{
  "name": "${name}",
  "target": "branch",
  "enforcement": "active",
  "conditions": {"ref_name": {"include": ["refs/heads/${name}"], "exclude": []}},
  "bypass_actors": [
    {"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"}
  ],
  "rules": [
    {"type": "deletion"},
    {"type": "non_fast_forward"},
    {"type": "pull_request", "parameters": {
      "required_approving_review_count": 0,
      "dismiss_stale_reviews_on_push": false,
      "require_code_owner_review": false,
      "require_last_push_approval": false,
      "required_review_thread_resolution": false,
      "allowed_merge_methods": ${methods}
    }},
    {"type": "required_status_checks", "parameters": {
      "strict_required_status_checks_policy": false,
      "do_not_enforce_on_create": false,
      "required_status_checks": [{"context": "validate"}]
    }}
  ]
}
JSON
}

apply() {
  local name="$1" methods="$2" ids id count
  ids="$(gh api "repos/${repo}/rulesets" --paginate --jq ".[] | select(.name == \"${name}\") | .id")"
  count="$(printf '%s' "$ids" | grep -c . || true)"
  if [ "$count" -gt 1 ]; then
    echo "error: ${count} rulesets are named ${name} (ids: $(echo $ids)); delete or rename the extras, then rerun" >&2
    exit 1
  fi
  if [ -n "$ids" ]; then
    id="$ids"
    ruleset "$name" "$methods" | gh api --method PUT "repos/${repo}/rulesets/${id}" --input - --jq .id >/dev/null
    echo "updated ruleset ${name} (${id})"
  else
    id="$(ruleset "$name" "$methods" | gh api --method POST "repos/${repo}/rulesets" --input - --jq .id)"
    echo "created ruleset ${name} (${id})"
  fi
  echo "bypass_actors ${name}: $(gh api "repos/${repo}/rulesets/${id}" --jq '.bypass_actors | tojson')"
}

# main: only beta promotions and hotfixes, always by merge commit.
apply main '["merge"]'
# beta: feature PRs by squash; merge commits only for the main -> beta sync PR.
apply beta '["squash", "merge"]'

gh api "repos/${repo}/rulesets" --paginate --jq '.[] | {id, name, enforcement}'
