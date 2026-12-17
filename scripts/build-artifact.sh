#!/usr/bin/env bash
# Builds the one-file frozen artifact for one platform and writes its
# SHA-256 checksum file next to it.
#
# Usage: build-artifact.sh VERSION OS ARCH
#   OS:   macos | windows | linux
#   ARCH: arm64 | x64
#
# Prints the artifact path (relative to the repo root) as its last stdout
# line, and writes dist/<name>.sha256 holding "<hash>  <name>" so the
# platform's own checksum tool verifies it with `-c` from inside dist/.
#
# This is the disaster-recovery build path. Normal release artifacts are
# produced by .github/workflows/release.yml from a versioned tag; do not
# hand-publish local builds.
set -euo pipefail

if [[ $# -ne 3 ]]; then
	echo "usage: build-artifact.sh VERSION OS ARCH" >&2
	echo "  OS: macos | windows | linux;  ARCH: arm64 | x64" >&2
	exit 2
fi

version=$1
os=$2
arch=$3

case "$os" in
macos | windows | linux) ;;
*)
	echo "build-artifact: error: unknown OS '$os' (expected macos, windows, or linux)" >&2
	exit 2
	;;
esac

case "$arch" in
arm64 | x64) ;;
*)
	echo "build-artifact: error: unknown ARCH '$arch' (expected arm64 or x64)" >&2
	exit 2
	;;
esac

repo_root=$(git rev-parse --show-toplevel)
cd "$repo_root"

ext=""
if [[ "$os" == "windows" ]]; then
	ext=".exe"
fi
name="task-tracker-${version}-${os}-${arch}${ext}"

# --noconfirm so a rerun over an existing dist/ cannot hang on a prompt (CI
# re-runs and local disaster-recovery builds both hit this).
# --copy-metadata bundles the distribution metadata the frozen `--version`
# reads (#59); without it the executable fails with PackageNotFoundError.
uv run --group native pyinstaller --onefile --console --noconfirm \
	--copy-metadata task-tracker \
	--name task-tracker --distpath dist --workpath build --specpath build \
	packaging/frozen_main.py

mv "dist/task-tracker${ext}" "dist/${name}"

# Hash from inside dist/ so the checksum file names the bare artifact.
# macOS has no sha256sum; shasum -a 256 writes the same "<hash>  <name>"
# format, so `-c` works with whichever tool the platform has.
if command -v sha256sum >/dev/null 2>&1; then
	(cd dist && sha256sum "$name" >"$name.sha256")
else
	(cd dist && shasum -a 256 "$name" >"$name.sha256")
fi

echo "dist/${name}"
