"""Write the Homebrew formula for one release to standard output.

Usage: render_formula.py VERSION DIST [--base-url URL]

DIST holds the `.sha256` file of each archive that `package-artifact.sh` made.
The release commits the output as `Formula/task-tracker.rb`, which makes this
repository its own tap.
"""

import argparse
import sys
from pathlib import Path

_RELEASES = "https://github.com/rgoshen/task-tracker/releases/download"

_FORMULA = """\
# Written by scripts/render_formula.py during a release. Do not edit by hand.
class TaskTracker < Formula
  desc "Command line task manager"
  homepage "https://github.com/rgoshen/task-tracker"
  version "{version}"
  license "MIT"

  on_macos do
    depends_on arch: :arm64

    url "{macos_arm64_url}"
    sha256 "{macos_arm64_sha}"
  end

  on_linux do
    on_arm do
      url "{linux_arm64_url}"
      sha256 "{linux_arm64_sha}"
    end

    on_intel do
      url "{linux_x64_url}"
      sha256 "{linux_x64_sha}"
    end
  end

  def install
    bin.install "task-tracker"
  end

  test do
    assert_equal "task-tracker #{{version}}", shell_output("#{{bin}}/task-tracker --version").strip
  end
end
"""


def main() -> int:
    """Print the formula, or name the checksum that is missing and fail."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("dist", type=Path)
    parser.add_argument("--base-url", help="where the archives are (default: GitHub)")
    args = parser.parse_args()

    base_url = args.base_url or f"{_RELEASES}/v{args.version}"
    values = {"version": args.version}
    for platform in ("macos-arm64", "linux-arm64", "linux-x64"):
        archive = f"task-tracker-{args.version}-{platform}.tar.gz"
        key = platform.replace("-", "_")
        try:
            checksum = (args.dist / f"{archive}.sha256").read_text(encoding="utf-8")
        except FileNotFoundError:
            print(f"render_formula: error: no checksum for {archive}", file=sys.stderr)
            return 1
        values[f"{key}_url"] = f"{base_url}/{archive}"
        values[f"{key}_sha"] = checksum.split()[0]

    sys.stdout.write(_FORMULA.format(**values))
    return 0


if __name__ == "__main__":
    sys.exit(main())
