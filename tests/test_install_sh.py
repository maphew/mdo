from __future__ import annotations

import hashlib
import io
import os
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
INSTALL_SH = REPO_ROOT / "docs" / "install.sh"
BASE_URL = "https://github.com/maphew/mdo/releases/latest/download/"


def _write_executable(path: Path, content: str) -> None:
    path.write_bytes(content.encode("utf-8"))
    path.chmod(0o755)


def _create_release_archive(
    fixture_dir: Path,
    directory: str,
    label: str,
    include_setup: bool = True,
) -> tuple[str, str]:
    asset = f"{directory}.tar.gz"
    archive_path = fixture_dir / asset

    scripts = {
        "mdo": (
            "#!/bin/sh\n"
            f'printf "%s\\n" "mdo {label} $*" >> "$TEST_CALL_LOG"\n'
            f'printf "mdo {label}\\n"\n'
        ),
        "mdo-open": "#!/bin/sh\nexit 0\n",
    }
    if include_setup:
        scripts["mdo-setup"] = (
            "#!/bin/sh\n"
            f'printf "%s\\n" "mdo-setup {label} $*" >> "$TEST_CALL_LOG"\n'
        )

    with tarfile.open(archive_path, "w:gz") as tar:
        for name, body in scripts.items():
            data = body.encode("utf-8")
            info = tarfile.TarInfo(name=f"{directory}/{name}")
            info.size = len(data)
            info.mode = 0o755
            tar.addfile(info, io.BytesIO(data))

    digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    return asset, digest


def _create_stubs(
    stub_dir: Path,
    fixture_dir: Path,
    call_log: Path,
    os_name: str = "Linux",
    arch: str = "x86_64",
) -> None:
    _write_executable(
        stub_dir / "uname",
        f"""#!/bin/sh
case "$1" in
  -s) echo "{os_name}" ;;
  -m) echo "{arch}" ;;
  *) echo "unexpected uname arg: $*" >&2; exit 1 ;;
esac
""",
    )

    _write_executable(
        stub_dir / "curl",
        f"""#!/bin/sh
set -eu
out=""
url=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    -o)
      out="$2"
      shift 2
      ;;
    -*)
      shift
      ;;
    *)
      url="$1"
      shift
      ;;
  esac
done
case "$url" in
  {BASE_URL}*)
    name="${{url#{BASE_URL}}}"
    ;;
  *)
    echo "unexpected download url: $url" >&2
    exit 99
    ;;
esac
printf "download %s\\n" "$name" >> "{call_log}"
src="{fixture_dir}/$name"
if [ ! -f "$src" ]; then
  exit 22
fi
cp "$src" "$out"
""",
    )


@unittest.skipUnless(
    os.name == "posix" and shutil.which("sh"),
    "POSIX shell tests require a POSIX environment",
)
class InstallShTests(unittest.TestCase):
    def _run_install(
        self,
        archives: list[tuple[str, str]],
        extra_sums: list[tuple[str, str]] | None = None,
        os_name: str = "Linux",
        arch: str = "x86_64",
        tamper_asset: str | None = None,
    ) -> tuple[subprocess.CompletedProcess[str], Path, list[str]]:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        tmp_path = Path(tmp.name)

        fixture_dir = tmp_path / "fixtures"
        stub_dir = tmp_path / "stubs"
        install_dir = tmp_path / "install"
        home_dir = tmp_path / "home"
        call_log = tmp_path / "calls.log"
        for directory in (fixture_dir, stub_dir, home_dir):
            directory.mkdir()
        call_log.write_text("", encoding="utf-8")

        checksum_lines: list[str] = []
        for directory, label in archives:
            asset, digest = _create_release_archive(
                fixture_dir,
                directory,
                label,
                include_setup=(os_name == "Linux"),
            )
            if asset == tamper_asset:
                digest = "0" * 64
            checksum_lines.append(f"{digest}  {asset}")
        for asset, digest in extra_sums or []:
            checksum_lines.append(f"{digest}  {asset}")

        (fixture_dir / "SHA256SUMS").write_bytes(
            ("\n".join(checksum_lines) + "\n").encode("utf-8")
        )

        _create_stubs(stub_dir, fixture_dir, call_log, os_name=os_name, arch=arch)

        env = os.environ.copy()
        env["PATH"] = f"{stub_dir}:{env.get('PATH', '')}"
        env["MDO_INSTALL_DIR"] = str(install_dir)
        env["HOME"] = str(home_dir)
        env["TEST_CALL_LOG"] = str(call_log)

        result = subprocess.run(
            ["sh", str(INSTALL_SH)],
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        calls = [
            line for line in call_log.read_text(encoding="utf-8").splitlines() if line
        ]
        return result, install_dir, calls

    def test_posix_shell_syntax(self) -> None:
        raw = INSTALL_SH.read_bytes()
        self.assertNotIn(b"\r", raw, "docs/install.sh must use LF line endings")
        result = subprocess.run(
            ["sh", "-n", str(INSTALL_SH)],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)

    def test_linux_prefers_musl_when_available(self) -> None:
        # List gnu before musl to match sorted SHA256SUMS order.
        result, install_dir, calls = self._run_install(
            archives=[
                ("mdo-x86_64-unknown-linux-gnu", "gnu-build"),
                ("mdo-x86_64-unknown-linux-musl", "musl-build"),
            ]
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("mdo musl-build", result.stdout)
        self.assertEqual(
            calls,
            [
                "download SHA256SUMS",
                "download mdo-x86_64-unknown-linux-musl.tar.gz",
                "mdo musl-build --version",
                "mdo-setup musl-build --register-launcher-only",
            ],
        )
        for name in ("mdo", "mdo-open", "mdo-setup"):
            bin_path = install_dir / name
            self.assertTrue(bin_path.is_file(), f"missing {name}")
            self.assertTrue(os.access(bin_path, os.X_OK), f"{name} is not executable")

    def test_linux_falls_back_to_gnu_when_musl_absent(self) -> None:
        result, install_dir, calls = self._run_install(
            archives=[("mdo-x86_64-unknown-linux-gnu", "gnu-build")]
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("mdo gnu-build", result.stdout)
        self.assertEqual(
            calls,
            [
                "download SHA256SUMS",
                "download mdo-x86_64-unknown-linux-gnu.tar.gz",
                "mdo gnu-build --version",
                "mdo-setup gnu-build --register-launcher-only",
            ],
        )
        for name in ("mdo", "mdo-open", "mdo-setup"):
            bin_path = install_dir / name
            self.assertTrue(bin_path.is_file(), f"missing {name}")
            self.assertTrue(os.access(bin_path, os.X_OK), f"{name} is not executable")

    def test_linux_fails_clearly_when_no_linux_archive_in_sha256sums(self) -> None:
        dummy_digest = "0" * 64
        result, install_dir, calls = self._run_install(
            archives=[],
            extra_sums=[
                ("mdo-universal-apple-darwin.tar.gz", dummy_digest),
                ("mdo-x86_64-pc-windows-msvc.zip", dummy_digest),
            ],
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no Linux x86_64 archive listed in SHA256SUMS", result.stderr)
        self.assertEqual(calls, ["download SHA256SUMS"])
        self.assertFalse((install_dir / "mdo").exists())

    def test_darwin_installs_universal_archive_without_mdo_setup(self) -> None:
        result, install_dir, calls = self._run_install(
            archives=[("mdo-universal-apple-darwin", "darwin-build")],
            os_name="Darwin",
            arch="arm64",
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("mdo darwin-build", result.stdout)
        self.assertEqual(
            calls,
            [
                "download SHA256SUMS",
                "download mdo-universal-apple-darwin.tar.gz",
                "mdo darwin-build --version",
            ],
        )
        for name in ("mdo", "mdo-open"):
            bin_path = install_dir / name
            self.assertTrue(bin_path.is_file(), f"missing {name}")
            self.assertTrue(os.access(bin_path, os.X_OK), f"{name} is not executable")
        self.assertFalse((install_dir / "mdo-setup").exists())

    def test_checksum_mismatch_aborts_before_install(self) -> None:
        result, install_dir, calls = self._run_install(
            archives=[("mdo-x86_64-unknown-linux-musl", "musl-build")],
            tamper_asset="mdo-x86_64-unknown-linux-musl.tar.gz",
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(
            calls,
            [
                "download SHA256SUMS",
                "download mdo-x86_64-unknown-linux-musl.tar.gz",
            ],
        )
        self.assertFalse((install_dir / "mdo").exists())


if __name__ == "__main__":
    unittest.main()
