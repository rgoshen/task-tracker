# Written by scripts/render_formula.py during a release. Do not edit by hand.
class TaskTracker < Formula
  desc "Command line task manager"
  homepage "https://github.com/rgoshen/task-tracker"
  version "0.6.0"
  license "MIT"

  on_macos do
    depends_on arch: :arm64

    url "https://github.com/rgoshen/task-tracker/releases/download/v0.6.0/task-tracker-0.6.0-macos-arm64.tar.gz"
    sha256 "c9fcf5ad9c5c37e7985ee6da579ac9eae6bfca56a4f69db4abb478265ed1a41b"
  end

  on_linux do
    on_arm do
      url "https://github.com/rgoshen/task-tracker/releases/download/v0.6.0/task-tracker-0.6.0-linux-arm64.tar.gz"
      sha256 "1ee4f6609debaed1c27a9489d6b1dbde3b0d461863c2cb1a6af9dceaf8ca85ef"
    end

    on_intel do
      url "https://github.com/rgoshen/task-tracker/releases/download/v0.6.0/task-tracker-0.6.0-linux-x64.tar.gz"
      sha256 "2c24228940df28d044e8ed9573e78ad3415c3c164aad470ab3f4c97c17df2bfb"
    end
  end

  def install
    bin.install "task-tracker"
  end

  test do
    assert_equal "task-tracker #{version}", shell_output("#{bin}/task-tracker --version").strip
  end
end
