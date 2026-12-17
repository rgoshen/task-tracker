# Written by scripts/render_formula.py during a release. Do not edit by hand.
class TaskTracker < Formula
  desc "Command line task manager"
  homepage "https://github.com/rgoshen/task-tracker"
  version "0.4.0"
  license "MIT"

  on_macos do
    depends_on arch: :arm64

    url "https://github.com/rgoshen/task-tracker/releases/download/v0.4.0/task-tracker-0.4.0-macos-arm64.tar.gz"
    sha256 "c47403de4212d17610b8d8325aaf5cef9bacdf722b3e492171663aa859d3d768"
  end

  on_linux do
    on_arm do
      url "https://github.com/rgoshen/task-tracker/releases/download/v0.4.0/task-tracker-0.4.0-linux-arm64.tar.gz"
      sha256 "3d4656de016d1416d73e6fcefe5217798c3cf4e2f6c6bdd7213ff300436a7915"
    end

    on_intel do
      url "https://github.com/rgoshen/task-tracker/releases/download/v0.4.0/task-tracker-0.4.0-linux-x64.tar.gz"
      sha256 "85c03f7e50281ee52261a4ff092d0165c1328bb091573b3495e6132e4f97d70d"
    end
  end

  def install
    bin.install "task-tracker"
  end

  test do
    assert_match "usage: task-tracker", shell_output("#{bin}/task-tracker --help")
  end
end
