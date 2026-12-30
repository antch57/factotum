class Factotum < Formula
  desc "Launch a lead agent that coordinates sub-agent groups for each client"
  # The homepage and url are placeholders that scripts/update_homebrew_formula.py rewrites on every release.
  homepage "https://github.com/OWNER/REPO"
  license "MIT"
  url "https://github.com/OWNER/REPO/releases/download/v0.0.0/factotum-0.0.0.tar.gz"
  sha256 "0000000000000000000000000000000000000000000000000000000000000000"

  conflicts_with "factotum-beta", because: "both install the factotum and fct commands"

  depends_on "gh"
  depends_on "git"
  depends_on :macos
  depends_on "python"

  def install
    libexec.install Dir["*"]
    bin.install_symlink libexec/"bin/factotum"
    bin.install_symlink libexec/"bin/factotum" => "fct"
  end

  def caveats
    <<~EOS
      Factotum needs Claude Code 2.1.295 or newer.
      Run `factotum setup` once to check the plugins factotum relies on.
    EOS
  end

  test do
    assert_match "Factotum", shell_output("#{bin}/factotum --version")
    assert_equal shell_output("#{bin}/factotum --version"), shell_output("#{bin}/fct --version")
  end
end
