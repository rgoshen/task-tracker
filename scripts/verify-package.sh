#!/usr/bin/env bash
# CI only: installs the package in DIST the way a user would, then runs the
# installed command. It needs sudo and changes the machine it runs on.
#
# Usage: verify-package.sh OS DIST EXPECTED_VERSION
set -euo pipefail

if [[ $# -ne 3 ]]; then
	echo "usage: verify-package.sh OS DIST EXPECTED_VERSION" >&2
	exit 2
fi

scripts=$(cd "$(dirname "$0")" && pwd)
dist=$(cd "$2" && pwd)

case "$1" in
macos)
	sudo installer -pkg "$dist"/*.pkg -target /
	installed=/usr/local/bin/task-tracker
	;;
linux)
	sudo apt-get install -y "$dist"/*.deb
	installed=/usr/bin/task-tracker
	;;
*)
	echo "verify-package: error: unknown OS '$1' (expected macos or linux)" >&2
	exit 2
	;;
esac

"$scripts/smoke-test.sh" "$installed" "$3"
