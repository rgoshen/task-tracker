#!/usr/bin/env bash
# CI only: installs a formula through a throwaway local tap, then runs it.
#
# Usage: verify-formula.sh FORMULA EXPECTED_VERSION
set -euo pipefail

if [[ $# -ne 2 ]]; then
	echo "usage: verify-formula.sh FORMULA EXPECTED_VERSION" >&2
	exit 2
fi

scripts=$(cd "$(dirname "$0")" && pwd)

brew tap-new --no-git task-tracker/check
cp "$1" "$(brew --repository task-tracker/check)/Formula/task-tracker.rb"
# The full name grants trust to this one formula.
brew install task-tracker/check/task-tracker
brew test task-tracker/check/task-tracker
"$scripts/smoke-test.sh" "$(brew --prefix)/bin/task-tracker" "$2"
