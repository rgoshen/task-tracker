#!/usr/bin/env bash
# Pushes a commit made in a workflow to a protected branch. The branch rules
# require the Branch Naming check on the pushed commit, and a GITHUB_TOKEN push
# starts no workflow, so this parks the commit on a temporary branch, dispatches
# the check there, waits, and then pushes the same commit. Never forces.
# Needs GH_TOKEN with actions: write.
# Usage: push-checked.sh <rev> <branch>
set -euo pipefail

if [[ $# -ne 2 ]]; then
	echo "usage: push-checked.sh <rev> <branch>" >&2
	exit 2
fi

sha=$(git rev-parse --verify "$1^{commit}")
target=$2
temp="bugfix/bot-${GITHUB_RUN_ID:-local}-${sha:0:7}"

git push --quiet origin "$sha:refs/heads/$temp"
trap 'git push --quiet origin --delete "$temp" || echo "push-checked: warning: delete $temp by hand" >&2' EXIT

gh workflow run branch-naming.yml --ref "$temp"

# A dispatched run takes a moment to be listed.
run_id=""
for _ in {1..30}; do
	run_id=$(gh run list --workflow branch-naming.yml --commit "$sha" \
		--branch "$temp" --event workflow_dispatch \
		--json databaseId --jq '.[0].databaseId // empty')
	[[ -n "$run_id" ]] && break
	sleep "${PUSH_CHECKED_DELAY:-2}"
done
if [[ -z "$run_id" ]]; then
	echo "push-checked: error: no Branch Naming run appeared for $sha" >&2
	exit 1
fi

gh run watch "$run_id" --exit-status
git push --quiet origin "$sha:refs/heads/$target"
