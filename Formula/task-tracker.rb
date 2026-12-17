# Written by scripts/render_formula.py during a release. Do not edit by hand.
class TaskTracker < Formula
  desc "Command line task manager"
  homepage "https://github.com/rgoshen/task-tracker"
  version "0.5.0"
  license "MIT"

  on_macos do
    depends_on arch: :arm64

    url "https://github.com/rgoshen/task-tracker/releases/download/v0.5.0/task-tracker-0.5.0-macos-arm64.tar.gz"
    sha256 "9d23de1f941fb22784f46e6016ac9d7e0ed856c03ef448f1e4b622e0eb2077cb"
  end

  on_linux do
    on_arm do
      url "https://github.com/rgoshen/task-tracker/releases/download/v0.5.0/task-tracker-0.5.0-linux-arm64.tar.gz"
      sha256 "3467582de7e3ba29f7b475324f8a0be3f631c7021f6727fad2e55d67d7ecf663"
    end

    on_intel do
      url "https://github.com/rgoshen/task-tracker/releases/download/v0.5.0/task-tracker-0.5.0-linux-x64.tar.gz"
      sha256 "355e9fa2aaaee3f6e0509751f68dbd6f805c963a5d1b736af2fc27db4f754703"
    end
  end

  def install
    bin.install "task-tracker"
  end

  test do
    assert_equal "task-tracker #{version}", shell_output("#{bin}/task-tracker --version").strip
  end
end
