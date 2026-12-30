#!/usr/bin/env bash
# Apply the main and beta branch rulesets designed in beta-release-channel.
# NOT run by the build. Run it only with the maintainer's go, after the remote
# beta branch exists and RELEASE_TOKEN (an admin's token) is set as a secret.
#
#   bash scripts/branch-protection.sh <owner>/<repo>
#
# Idempotent: updates the ruleset with the same name, otherwise creates it. If
# several rulesets share a name it stops and lists their ids (fix it by hand).
# Two more rulesets, protect-beta-from-deletion and protect-main-from-deletion,
# only forbid deleting the branch and have no bypass actors.
# Duplicate names are checked for all four rulesets before anything is written.
# Bypass (main and beta rulesets): the Repository admin role (actor_id 5), mode
# "always". RELEASE_TOKEN is the owner's token, so release-commit pushes to main
# and the beta fast-forward from sync-beta.yml bypass these rules. Tags are not
# covered by branch rulesets. After applying, the resulting bypass_actors are
# printed: check that actor_id 5 really is the Repository admin role in your
# repository. The two deletion rulesets print an empty bypass list: expected.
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

# A ruleset that only forbids deleting one branch, with no bypass actors: nobody,
# admins included, can delete the branch through it.
deletion_ruleset() {
  local name="$1" branch="$2"
  cat <<JSON
{
  "name": "${name}",
  "target": "branch",
  "enforcement": "active",
  "conditions": {"ref_name": {"include": ["refs/heads/${branch}"], "exclude": []}},
  "bypass_actors": [],
  "rules": [{"type": "deletion"}]
}
JSON
}

# ruleset_ids <name>: print the ids of the rulesets with that name; stop if there are several.
ruleset_ids() {
  local name="$1" ids count
  # Command substitutions do not inherit set -e: stop explicitly if gh fails.
  ids="$(gh api "repos/${repo}/rulesets" --paginate --jq ".[] | select(.name == \"${name}\") | .id")" || exit 1
  count="$(printf '%s' "$ids" | grep -c . || true)"
  if [ "$count" -gt 1 ]; then
    echo "error: ${count} rulesets are named ${name} (ids: $(echo $ids)); delete or rename the extras, then rerun" >&2
    exit 1
  fi
  printf '%s' "$ids"
}

# apply <name> <existing id or empty> <body command> [args...]: the body command prints the ruleset JSON.
apply() {
  local name="$1" ids="$2" id
  shift 2
  if [ -n "$ids" ]; then
    id="$ids"
    "$@" | gh api --method PUT "repos/${repo}/rulesets/${id}" --input - --jq .id >/dev/null
    echo "updated ruleset ${name} (${id})"
  else
    id="$("$@" | gh api --method POST "repos/${repo}/rulesets" --input - --jq .id)"
    echo "created ruleset ${name} (${id})"
  fi
  echo "bypass_actors ${name}: $(gh api "repos/${repo}/rulesets/${id}" --jq '.bypass_actors | tojson')"
}

# Check every name for duplicates first, so a duplicate never leaves a partial apply.
# Each name is looked up once; apply reuses the ids (no second lookup that could fail).
ids_main="$(ruleset_ids main)"
ids_beta="$(ruleset_ids beta)"
ids_protect_beta="$(ruleset_ids protect-beta-from-deletion)"
ids_protect_main="$(ruleset_ids protect-main-from-deletion)"

# main: only beta promotions and hotfixes, always by merge commit.
apply main "$ids_main" ruleset main '["merge"]'
# beta: feature PRs by squash; merge commits only for the main -> beta sync PR.
apply beta "$ids_beta" ruleset beta '["squash", "merge"]'

# Deletion guards: no bypass actors, so even admins cannot delete main or beta.
# Deleting a branch after its pull request merges ("delete branch on merge") is a
# repository setting, untouched here, and never targets these two branches.
apply protect-beta-from-deletion "$ids_protect_beta" deletion_ruleset protect-beta-from-deletion beta
apply protect-main-from-deletion "$ids_protect_main" deletion_ruleset protect-main-from-deletion main

gh api "repos/${repo}/rulesets" --paginate --jq '.[] | {id, name, enforcement}'
