from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def load_script(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, REPO_ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check_docs = load_script("check_docs", "scripts/check-docs.py")
build_docs = load_script("build_docs", "scripts/build-docs.py")


class CheckDocsTests(unittest.TestCase):
    def test_normalize_help_text_normalizes_windows_usage_and_trailing_spaces(
        self,
    ) -> None:
        raw = "Tool desc\r\n\r\nUsage: mdo.exe [OPTIONS] [INPUT]   \r\n\r\n  -h, --help   \r\n          Print help\r\n\r\n"
        expected = (
            "Tool desc\n\nUsage: mdo [OPTIONS] [INPUT]\n\n  -h, --help\n          Print help"
        )
        self.assertEqual(check_docs.normalize_help_text(raw), expected)

    def test_normalize_readme_html_ignores_mtime_only(self) -> None:
        a = (
            '<!DOCTYPE html>\n<meta name="generator" content="mdo 0.6.3">\n'
            '<footer class="mdo-source-meta">Source modified: '
            '<time datetime="2026-12-01T00:00:00Z">December 1, 2026, 12:00 AM UTC</time></footer>\n'
        )
        b = (
            '<!DOCTYPE html>\r\n<meta name="generator" content="mdo 0.6.3">\r\n'
            '<footer class="mdo-source-meta">Source modified: '
            '<time datetime="2026-12-30T19:00:00Z">December 30, 2026, 7:00 PM UTC</time></footer>\r\n'
        )
        c = a.replace("0.6.3", "0.6.2")
        self.assertEqual(
            check_docs.normalize_readme_html(a),
            check_docs.normalize_readme_html(b),
        )
        self.assertNotEqual(
            check_docs.normalize_readme_html(a),
            check_docs.normalize_readme_html(c),
        )

    def test_extract_local_links_ignores_code_and_external_urls(self) -> None:
        markdown = (
            "See [usage](usage.md#examples) and [site](https://example.com/a.md).\n"
            "Ignore `[fake](missing-inline.md)` and [anchor](#section).\n"
            "Also check ![img](assets/pic.jpg).\n"
            "```markdown\n"
            "[fenced](missing-fenced.md)\n"
            "```\n"
            "~~~md\n"
            "[tilde](missing-tilde.md)\n"
            "~~~\n"
            "Mail [me](mailto:a@example.com).\n"
        )
        self.assertEqual(
            check_docs.extract_local_links(markdown),
            ["usage.md", "assets/pic.jpg"],
        )

    def test_check_local_links_catches_missing_file_and_ignores_staged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs" / "staged-for-removal").mkdir(parents=True)
            (root / "docs" / "ok.md").write_text("# OK\n", encoding="utf-8")
            (root / "docs" / "index.md").write_text(
                "[ok](ok.md) [broken](nope.md)\n", encoding="utf-8"
            )
            (root / "docs" / "staged-for-removal" / "old.md").write_text(
                "[ignored](also-missing.md)\n", encoding="utf-8"
            )
            errors = check_docs.check_local_links(
                ["docs/ok.md", "docs/index.md", "docs/staged-for-removal/old.md"],
                root,
            )
            self.assertEqual(errors, ["Broken relative link in docs/index.md: nope.md"])

    def test_build_docs_excludes_inventory_and_staged_dir(self) -> None:
        self.assertTrue(build_docs.should_skip("docs/DOC_INVENTORY.md"))
        self.assertTrue(build_docs.should_skip("docs/staged-for-removal/v0.6.0.md"))
        self.assertTrue(build_docs.should_skip("docs/staged-for-removal/MANIFEST.md"))
        self.assertFalse(build_docs.should_skip("docs/index.md"))
        self.assertFalse(build_docs.should_skip("docs/adr/0001-rename-to-mdo.md"))

    def test_inventory_coverage_requires_table_first_column_and_recurses(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            staged = root / "docs" / "staged-for-removal"
            (staged / "sub").mkdir(parents=True)
            (root / "docs" / "DOC_INVENTORY.md").write_text(
                "README.md is mentioned in prose only.\n\n"
                "| Path | Seam |\n"
                "| --- | --- |\n"
                "| `docs/ok.md` | User-facing |\n",
                encoding="utf-8",
            )
            (staged / "MANIFEST.md").write_text(
                "| Staged file | Reason |\n"
                "| --- | --- |\n"
                "| `old.md` | obsolete |\n",
                encoding="utf-8",
            )
            (staged / "old.md").write_text("# Old\n", encoding="utf-8")
            (staged / "sub" / "nested.md").write_text("# Nested\n", encoding="utf-8")

            errors = check_docs.check_inventory_coverage(
                ["README.md", "docs/ok.md", "docs/staged-for-removal/old.md"],
                root,
            )
            self.assertEqual(
                errors,
                [
                    "Missing from docs/DOC_INVENTORY.md table: README.md",
                    "Missing from docs/staged-for-removal/MANIFEST.md table: sub/nested.md",
                ],
            )

    def test_parse_nul_paths_preserves_utf8_and_spaces(self) -> None:
        raw = "docs/café notes.md\0README.md\0"
        self.assertEqual(
            check_docs.parse_nul_paths(raw),
            ["README.md", "docs/café notes.md"],
        )


if __name__ == "__main__":
    unittest.main()
