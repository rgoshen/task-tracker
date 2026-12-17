#!/usr/bin/env bash
# Turns one built executable into what a user installs: a .pkg on macOS or a
# .deb on Linux, plus a .tar.gz that the Homebrew formula downloads. Each gets a
# "<hash>  <name>" .sha256 file beside it.
#
# Usage: package-artifact.sh VERSION OS ARCH BINARY OUTDIR
#   OS:   macos | linux (Windows publishes its .exe as built)
#   ARCH: arm64 | x64
#
# The packages are unsigned by the owner's decision (2026-12-16).
set -euo pipefail

if [[ $# -ne 5 ]]; then
	echo "usage: package-artifact.sh VERSION OS ARCH BINARY OUTDIR" >&2
	exit 2
fi

version=$1
os=$2
arch=$3
binary=$4
mkdir -p "$5"
outdir=$(cd "$5" && pwd)
name="task-tracker-${version}-${os}-${arch}"

staging=$(mktemp -d)
trap 'rm -rf "$staging"' EXIT

checksum() {
	# macOS has no sha256sum; shasum -a 256 writes the same format.
	if command -v sha256sum >/dev/null 2>&1; then
		(cd "$outdir" && sha256sum "$1" >"$1.sha256")
	else
		(cd "$outdir" && shasum -a 256 "$1" >"$1.sha256")
	fi
}

install -d "$staging/archive"
install -m 755 "$binary" "$staging/archive/task-tracker"
# Without this, macOS tar adds a `._task-tracker` entry for extended attributes.
COPYFILE_DISABLE=1 tar -czf "$outdir/$name.tar.gz" -C "$staging/archive" task-tracker
checksum "$name.tar.gz"

case "$os" in
macos)
	install -d "$staging/root/usr/local/bin"
	install -m 755 "$binary" "$staging/root/usr/local/bin/task-tracker"
	pkgbuild --root "$staging/root" --install-location / \
		--identifier io.github.rgoshen.task-tracker --version "$version" \
		"$outdir/$name.pkg" >&2
	checksum "$name.pkg"
	;;
linux)
	case "$arch" in
	x64) debian_arch=amd64 ;;
	arm64) debian_arch=arm64 ;;
	*)
		echo "package-artifact: error: unknown ARCH '$arch'" >&2
		exit 2
		;;
	esac
	install -d "$staging/root/DEBIAN" "$staging/root/usr/bin"
	# mktemp makes the folder owner-only, and dpkg records the root's mode.
	chmod 755 "$staging/root"
	install -m 755 "$binary" "$staging/root/usr/bin/task-tracker"
	cat >"$staging/root/DEBIAN/control" <<CONTROL
Package: task-tracker
Version: $version
Architecture: $debian_arch
Maintainer: rgoshen <rgoshen@users.noreply.github.com>
Depends: libc6
Section: utils
Priority: optional
Homepage: https://github.com/rgoshen/task-tracker
Description: Command line task manager
CONTROL
	dpkg-deb --build --root-owner-group "$staging/root" "$outdir/$name.deb" >&2
	checksum "$name.deb"
	;;
*)
	echo "package-artifact: error: unknown OS '$os' (expected macos or linux)" >&2
	exit 2
	;;
esac
