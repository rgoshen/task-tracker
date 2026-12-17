#!/usr/bin/env bash
# Runs an installed or freshly built task-tracker through its commands.
#
# Usage: smoke-test.sh COMMAND
#   COMMAND is a name on PATH or an absolute path.
set -euo pipefail

if [[ $# -ne 1 ]]; then
	echo "usage: smoke-test.sh COMMAND" >&2
	exit 2
fi

cli=$1
work=$(mktemp -d)
cd "$work"

"$cli" --help >/dev/null
"$cli" add "Buy milk" -p HIGH
"$cli" list | grep -q "Buy milk"
"$cli" update 1 -n "Buy oat milk"
echo y | "$cli" delete 1
if "$cli" add x -p URGENT >/dev/null 2>&1; then
	echo "smoke-test: error: expected a bad priority to fail" >&2
	exit 1
fi
echo "smoke test passed: $cli"
