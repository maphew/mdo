#!/usr/bin/env python3
"""Deterministic documentation freshness, link, and inventory checks.

Checks:
  1. docs/usage.md CLI help block matches live `mdo --help` output.
  2. README.html matches a fresh `mdo README.md` render (ignoring the
     filesystem mtime inside `.mdo-source-meta`).
  3. Relative Markdown links resolve to existing files or directories across
     tracked `*.md` files (excluding docs/staged-for-removal/).
  4. docs/DOC_INVENTORY.md covers 100% of tracked `*.md` files (excluding
     docs/staged-for-removal/), and docs/staged-for-removal/MANIFEST.md lists
     every other file in docs/staged-for-removal/.

Pass --update-cli-help to regenerate the CLI help block in docs/usage.md.
Set MDO_BIN to reuse an already-built mdo binary; otherwise uses `cargo run`.
"""

from __future__ import annotations

import argparse
import difflib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote


REPO_ROOT = Path(__file__).resolve().parents[1]
USAGE_MD = REPO_ROOT / "docs" / "usage.md"
README_MD = REPO_ROOT / "README.md"
README_HTML = REPO_ROOT / "README.html"
INVENTORY_REL = Path("docs") / "DOC_INVENTORY.md"
STAGED_REL = Path("docs") / "staged-for-removal"
MANIFEST_NAME = "MANIFEST.md"

CLI_BEGIN = "<!-- BEGIN GENERATED: mdo --help -->"
CLI_END = "<!-- END GENERATED: mdo --help -->"
CLI_BLOCK_RE = re.compile(
    rf"({re.escape(CLI_BEGIN)}\n```text\n)(.*?)(\n```\n{re.escape(CLI_END)})",
    re.DOTALL,
)
SOURCE_META_RE = re.compile(
    r'(<footer class="mdo-source-meta">Source modified: )'
    r'<time datetime="[^"]*">[^<]*</time>'
    r"(</footer>)"
)
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"(`+)(?!`)(.*?)(?<!`)\1")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
EXTERNAL_SCHEME_RE = re.compile(r"^(?:https?|mailto|data|tel):", re.IGNORECASE)


def mdo_command(*args: str) -> list[str]:
    mdo_bin = os.environ.get("MDO_BIN")
    if mdo_bin:
        return [mdo_bin, *args]
    return ["cargo", "run", "--quiet", "--", *args]


def normalize_help_text(text: str) -> str:
    text = text.replace("\r\n", "\n")
    text = re.sub(r"^Usage:\s+mdo\.exe\b", "Usage: mdo", text, flags=re.MULTILINE)
    lines = [line.rstrip() for line in text.split("\n")]
    return "\n".join(lines).strip("\n")


def normalize_readme_html(html: str) -> str:
    html = html.replace("\r\n", "\n")
    return SOURCE_META_RE.sub(
        r'\1<time datetime="NORMALIZED">NORMALIZED</time>\2',
        html,
    )


def strip_fenced_code_and_inline_code(markdown: str) -> str:
    kept_lines: list[str] = []
    fence_char: str | None = None
    fence_len = 0

    for line in markdown.replace("\r\n", "\n").split("\n"):
        match = FENCE_RE.match(line)
        if match:
            marker = match.group(1)
            if fence_char is None:
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                fence_char = None
                fence_len = 0
            continue
        if fence_char is not None:
            continue
        kept_lines.append(INLINE_CODE_RE.sub("", line))

    return "\n".join(kept_lines)


def extract_local_links(markdown: str) -> list[str]:
    cleaned = strip_fenced_code_and_inline_code(markdown)
    targets: list[str] = []

    for raw in MD_LINK_RE.findall(cleaned):
        target = raw.strip()
        if not target:
            continue
        if target.startswith("<") and ">" in target:
            target = target[1 : target.index(">")].strip()
        else:
            # Drop optional link title: path "title" or path 'title'
            target = target.split()[0]

        if target.startswith("#") or EXTERNAL_SCHEME_RE.match(target):
            continue

        path_part = target.split("#", 1)[0].split("?", 1)[0]
        if path_part:
            targets.append(unquote(path_part))

    return targets


def parse_nul_paths(raw: str) -> list[str]:
    return sorted(entry for entry in raw.split("\0") if entry)


def extract_table_first_column(markdown: str) -> set[str]:
    entries: set[str] = set()
    for line in markdown.replace("\r\n", "\n").splitlines():
        stripped = line.lstrip()
        if not stripped.startswith("|"):
            continue
        cells = stripped.split("|")
        if len(cells) < 3:
            continue
        first = cells[1].strip()
        if not first or re.fullmatch(r":?-{3,}:?", first):
            continue
        value = first.strip("`").strip()
        if value:
            entries.add(value)
    return entries


def tracked_markdown_files(repo_root: Path = REPO_ROOT) -> list[str]:
    result = subprocess.run(
        ["git", "-c", "core.quotepath=false", "ls-files", "-z", "--", "*.md"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return parse_nul_paths(result.stdout)


def run_mdo_help() -> str:
    result = subprocess.run(
        mdo_command("--help"),
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return normalize_help_text(result.stdout)


def update_cli_help() -> int:
    live = run_mdo_help()
    content = USAGE_MD.read_text(encoding="utf-8").replace("\r\n", "\n")
    match = CLI_BLOCK_RE.search(content)
    if not match:
        print(
            f"FAIL: could not find {CLI_BEGIN} ... {CLI_END} block in docs/usage.md",
            file=sys.stderr,
        )
        return 1
    updated = content[: match.start(2)] + live + content[match.end(2) :]
    USAGE_MD.write_text(updated, encoding="utf-8", newline="\n")
    print("Updated CLI help block in docs/usage.md.")
    return 0


def check_cli_help() -> list[str]:
    live = run_mdo_help()
    content = USAGE_MD.read_text(encoding="utf-8").replace("\r\n", "\n")
    match = CLI_BLOCK_RE.search(content)
    if not match:
        return [
            f"docs/usage.md is missing generated markers: {CLI_BEGIN} / {CLI_END}"
        ]
    recorded = normalize_help_text(match.group(2))
    if recorded == live:
        return []
    diff = "".join(
        difflib.unified_diff(
            recorded.splitlines(keepends=True),
            live.splitlines(keepends=True),
            fromfile="docs/usage.md (recorded)",
            tofile="mdo --help (live)",
        )
    )
    return [
        "docs/usage.md CLI help block is out of date.\n"
        f"{diff}\n"
        "Run: python3 scripts/check-docs.py --update-cli-help"
    ]


def check_readme_html() -> list[str]:
    if not README_HTML.is_file():
        return ["README.html is missing. Run: cargo run --quiet -- README.md"]
    committed = normalize_readme_html(README_HTML.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="mdo-check-docs-") as tmpdir:
        tmp_dir = Path(tmpdir)
        tmp_in = tmp_dir / "README.md"
        tmp_out = tmp_dir / "README.html"
        # Render alongside a copy of README.md so output sits in the same
        # directory as input and no <base href> tag is injected.
        tmp_in.write_bytes(README_MD.read_bytes())
        subprocess.run(
            mdo_command("--output", str(tmp_out), str(tmp_in)),
            cwd=REPO_ROOT,
            check=True,
        )
        fresh = normalize_readme_html(tmp_out.read_text(encoding="utf-8"))
    if committed == fresh:
        return []
    diff = "".join(
        difflib.unified_diff(
            committed.splitlines(keepends=True),
            fresh.splitlines(keepends=True),
            fromfile="README.html (committed, normalized)",
            tofile="mdo README.md (fresh, normalized)",
        )
    )
    return [
        "README.html is out of date with README.md / mdo output.\n"
        f"{diff[:2000]}\n"
        "Run: cargo run --quiet -- README.md"
    ]


def check_local_links(md_files: list[str], repo_root: Path = REPO_ROOT) -> list[str]:
    errors: list[str] = []
    for rel in md_files:
        if rel.startswith("docs/staged-for-removal/"):
            continue
        source = repo_root / rel
        if not source.is_file():
            continue
        text = source.read_text(encoding="utf-8")
        for target in extract_local_links(text):
            resolved = (source.parent / target).resolve()
            if not resolved.exists():
                errors.append(f"Broken relative link in {rel}: {target}")
    return errors


def check_inventory_coverage(
    md_files: list[str], repo_root: Path = REPO_ROOT
) -> list[str]:
    errors: list[str] = []
    inventory_path = repo_root / INVENTORY_REL
    inventory_text = inventory_path.read_text(encoding="utf-8")
    inventory_entries = extract_table_first_column(inventory_text)
    for rel in md_files:
        if rel.startswith("docs/staged-for-removal/"):
            continue
        if rel not in inventory_entries:
            errors.append(f"Missing from docs/DOC_INVENTORY.md table: {rel}")

    staged_dir = repo_root / STAGED_REL
    if staged_dir.is_dir():
        manifest_path = staged_dir / MANIFEST_NAME
        staged_items = sorted(
            p.relative_to(staged_dir).as_posix()
            for p in staged_dir.rglob("*")
            if p.is_file() and p != manifest_path
        )
        if staged_items and not manifest_path.is_file():
            errors.append("docs/staged-for-removal/MANIFEST.md is missing")
        elif manifest_path.is_file():
            manifest_entries = extract_table_first_column(
                manifest_path.read_text(encoding="utf-8")
            )
            for name in staged_items:
                if name not in manifest_entries:
                    errors.append(
                        f"Missing from docs/staged-for-removal/MANIFEST.md table: {name}"
                    )
    return errors


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--update-cli-help",
        action="store_true",
        help="Regenerate the CLI help block in docs/usage.md",
    )
    args = parser.parse_args(argv)

    if args.update_cli_help:
        return update_cli_help()

    md_files = tracked_markdown_files(REPO_ROOT)
    checks = [
        ("CLI --help freshness", check_cli_help),
        ("README.html freshness", check_readme_html),
        ("Local Markdown links", lambda: check_local_links(md_files, REPO_ROOT)),
        (
            "Inventory and staged-bin coverage",
            lambda: check_inventory_coverage(md_files, REPO_ROOT),
        ),
    ]

    failed = False
    for name, fn in checks:
        errors = fn()
        if errors:
            failed = True
            print(f"FAIL: {name}")
            for err in errors:
                print(f"  {err}")
        else:
            print(f"PASS: {name}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
