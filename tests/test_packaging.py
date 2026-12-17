"""A release must be something a user can install."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring

import hashlib
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

_SCRIPTS = Path(__file__).parent.parent / "scripts"

# The packaging tools are per platform: `pkgbuild` ships with macOS and
# `dpkg-deb` with Debian-family Linux. Windows publishes its `.exe` as built.
_NEEDS_PKGBUILD = pytest.mark.skipif(
    shutil.which("pkgbuild") is None, reason="pkgbuild is macOS only"
)
_NEEDS_DPKG = pytest.mark.skipif(
    sys.platform != "linux" or shutil.which("dpkg-deb") is None,
    reason="dpkg-deb on Linux only",
)


def _package(folder: Path, os_name: str, arch: str) -> Path:
    binary = folder / "built"
    binary.write_text("#!/bin/sh\necho task-tracker\n", encoding="utf-8")
    dist = folder / "dist"
    script = str(_SCRIPTS / "package-artifact.sh")
    subprocess.run(
        ["bash", script, "1.2.3", os_name, arch, str(binary), str(dist)],
        check=True,
    )
    return dist


def _assert_checksummed(artifact: Path) -> None:
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    checksum = artifact.with_name(f"{artifact.name}.sha256")

    assert checksum.read_text(encoding="utf-8").split() == [digest, artifact.name]


def _assert_runnable_archive(artifact: Path) -> None:
    with tarfile.open(artifact) as archive:
        [member] = archive.getmembers()

    assert member.name == "task-tracker"
    assert member.mode & 0o111


@_NEEDS_PKGBUILD
def test_macos_gets_an_installer_that_puts_the_command_on_the_path(tmp_path: Path):
    dist = _package(tmp_path, "macos", "arm64")
    installer = dist / "task-tracker-1.2.3-macos-arm64.pkg"

    payload = subprocess.run(
        ["pkgutil", "--payload-files", str(installer)],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split()

    assert "./usr/local/bin/task-tracker" in payload
    _assert_checksummed(installer)
    _assert_runnable_archive(dist / "task-tracker-1.2.3-macos-arm64.tar.gz")
    _assert_checksummed(dist / "task-tracker-1.2.3-macos-arm64.tar.gz")


@_NEEDS_DPKG
@pytest.mark.parametrize(
    ("arch", "debian_arch"), [("x64", "amd64"), ("arm64", "arm64")]
)
def test_linux_gets_a_deb_that_puts_the_command_on_the_path(
    tmp_path: Path, arch: str, debian_arch: str
):
    dist = _package(tmp_path, "linux", arch)
    installer = dist / f"task-tracker-1.2.3-linux-{arch}.deb"

    def query(*arguments: str) -> str:
        return subprocess.run(
            ["dpkg-deb", *arguments], check=True, capture_output=True, text=True
        ).stdout

    assert query("--field", str(installer), "Architecture").strip() == debian_arch
    assert query("--field", str(installer), "Version").strip() == "1.2.3"
    assert "./usr/bin/task-tracker" in query("--contents", str(installer))
    _assert_checksummed(installer)
    _assert_runnable_archive(dist / f"task-tracker-1.2.3-linux-{arch}.tar.gz")


def test_pyinstaller_bundles_task_tracker_metadata():
    # The frozen `--version` reads the installed distribution metadata (#59), so
    # the build must copy it in explicitly instead of relying on PyInstaller
    # hook inference for a statically visible lookup.
    script = (_SCRIPTS / "build-artifact.sh").read_text(encoding="utf-8")

    assert "--copy-metadata task-tracker" in script


# --- the Homebrew formula ---

_PLATFORMS = ("macos-arm64", "linux-arm64", "linux-x64")


def _render(dist: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(_SCRIPTS / "render_formula.py"), "1.2.3", str(dist)],
        check=False,
        capture_output=True,
        text=True,
    )


def _write_checksums(dist: Path, platforms: tuple[str, ...]) -> None:
    for number, platform in enumerate(platforms, 1):
        name = f"task-tracker-1.2.3-{platform}.tar.gz"
        (dist / f"{name}.sha256").write_text(
            f"{str(number) * 64}  {name}\n", encoding="utf-8"
        )


def test_the_formula_points_each_platform_at_its_own_archive(tmp_path: Path):
    _write_checksums(tmp_path, _PLATFORMS)

    formula = _render(tmp_path).stdout

    assert 'version "1.2.3"' in formula
    assert 'bin.install "task-tracker"' in formula
    release = "https://github.com/rgoshen/task-tracker/releases/download/v1.2.3"
    for number, platform in enumerate(_PLATFORMS, 1):
        url = f'url "{release}/task-tracker-1.2.3-{platform}.tar.gz"'
        following = formula.split(url)[1].split("\n")[1]

        assert following.strip() == f'sha256 "{str(number) * 64}"'


def test_the_formula_test_asserts_the_exact_version(tmp_path: Path):
    # `brew test` runs against the published formula: a help-only check would
    # pass even when the installed command reports the wrong version (#59).
    _write_checksums(tmp_path, _PLATFORMS)

    formula = _render(tmp_path).stdout

    assert (
        'assert_equal "task-tracker #{version}", '
        'shell_output("#{bin}/task-tracker --version").strip'
    ) in formula
    assert 'assert_match "usage: task-tracker"' not in formula


def test_the_formula_is_not_written_when_a_checksum_is_missing(tmp_path: Path):
    _write_checksums(tmp_path, _PLATFORMS[:2])

    result = _render(tmp_path)

    assert result.returncode != 0
    assert not result.stdout
    assert "linux-x64" in result.stderr
