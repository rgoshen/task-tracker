# Written by scripts/render_formula.py during a release. Do not edit by hand.
class TaskTracker < Formula
  desc "Command line task manager"
  homepage "https://github.com/rgoshen/task-tracker"
  version "0.7.0"
  license "MIT"

  on_macos do
    depends_on arch: :arm64

    url "https://github.com/rgoshen/task-tracker/releases/download/v0.7.0/task-tracker-0.7.0-macos-arm64.tar.gz"
    sha256 "c964ba7711e43bc9652e4e2ea66fb8df239dde62c20b9fed3e6d339b7cc39cd0"
  end

  on_linux do
    on_arm do
      url "https://github.com/rgoshen/task-tracker/releases/download/v0.7.0/task-tracker-0.7.0-linux-arm64.tar.gz"
      sha256 "dddb2c4e7eef0b7474041c38de8d2b72c584942fc9e18f4fd21c76283eea892e"
    end

    on_intel do
      url "https://github.com/rgoshen/task-tracker/releases/download/v0.7.0/task-tracker-0.7.0-linux-x64.tar.gz"
      sha256 "9f083e2b36f54ab3069c4614f72ed8780f4d044addfaafdaeea7d36bff909d0c"
    end
  end

  def install
    bin.install "task-tracker"
  end

  test do
    assert_equal "task-tracker #{version}", shell_output("#{bin}/task-tracker --version").strip
  end
end
