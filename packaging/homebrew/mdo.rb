class Mdo < Formula
  desc "Convert Markdown to standalone HTML5 documents"
  homepage "https://maphew.github.io/mdo/"
  version "0.6.2"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    url "https://github.com/maphew/mdo/releases/download/v0.6.2/mdo-universal-apple-darwin.tar.gz"
    sha256 "abd31fc87f5d20c8de30f1683d0703ac5c81e5a8e640578031bbe0f2468d2957"
  end

  on_linux do
    on_intel do
      url "https://github.com/maphew/mdo/releases/download/v0.6.2/mdo-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "5eb7a8874bb84cf3b85f7d272cbc721ce7eff18def3c830262c3c8d450aa9c76"
    end
  end

  def install
    bin.install "mdo"
    bin.install "mdo-open"
    bin.install "mdo-setup" if OS.linux?
    doc.install "CHANGELOG.md", "README.md"
    license.install "LICENSE-APACHE", "LICENSE-MIT"
  end

  test do
    (testpath/"input.md").write("# Hello\n")
    system bin/"mdo", testpath/"input.md", "--output", testpath/"output.html"
    assert_match "<h1>Hello</h1>", (testpath/"output.html").read
  end
end
