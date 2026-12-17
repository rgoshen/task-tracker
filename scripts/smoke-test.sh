#!/usr/bin/env bash
# Runs an installed or freshly built task-tracker through its commands.
#
# Usage: smoke-test.sh COMMAND EXPECTED_VERSION
#   COMMAND is a name on PATH or an absolute path.
#   EXPECTED_VERSION is the version COMMAND must report.
set -euo pipefail

if [[ $# -ne 2 ]]; then
	echo "usage: smoke-test.sh COMMAND EXPECTED_VERSION" >&2
	exit 2
fi

cli=$1
expected_version=$2

# The reported version must equal the expected one exactly, before any command
# runs: a substring match, or a --version that merely succeeds, would let an
# artifact of the wrong version pass (#59). Command substitution trims the
# trailing newline, so the comparison is of the complete outputs, and `tr`
# removes the carriage returns a Windows pipe adds, so the windows-latest
# release leg agrees too.
actual=$("$cli" --version | tr -d "\r")
if [[ "$actual" != "task-tracker $expected_version" ]]; then
	echo "smoke-test: error: expected version output 'task-tracker $expected_version', got '$actual'" >&2
	exit 1
fi

work=$(mktemp -d)
cd "$work"

"$cli" --help >/dev/null
"$cli" add "Buy milk" -p HIGH
"$cli" list | grep -q "Buy milk"
"$cli" update 1 -n "Buy oat milk"
"$cli" add "Finish report"
# SC1010: `done` here is the command's name, not a loop terminator.
# shellcheck disable=SC1010
"$cli" done 2 | tr -d "\r" | grep -qx "Updated task 2: Finish report"
"$cli" list --all | grep -q "DONE"
echo y | "$cli" delete 1
if "$cli" add x -p URGENT >/dev/null 2>&1; then
	echo "smoke-test: error: expected a bad priority to fail" >&2
	exit 1
fi
echo "smoke test passed: $cli"
