# Security Policy

## Reporting a vulnerability

Please report suspected vulnerabilities privately via
[GitHub private vulnerability reporting](https://github.com/maphew/mdo/security/advisories/new)
rather than opening a public issue. You should get a first response within a
week; this is a spare-time project, so please allow some slack.

## Scope notes

- mdo renders local Markdown files to local HTML. It makes **no network
  calls at runtime** — styling is embedded at build time.
- Raw HTML inside Markdown is **sanitized by default** (scripts,
  event-handler attributes, SVG, and MathML removed, via
  [ammonia](https://crates.io/crates/ammonia)).
  The `--unsafe-html` flag disables that sanitization and is documented as
  trusted-input-only; output produced with `--unsafe-html` on hostile input is
  outside the threat model.
- Syntax highlighting is spliced before `ammonia` sanitization, and fenced
  code blocks larger than 200 KiB fall back to plain escaped code to avoid
  superlinear regex stalls.
- Custom `--css` escapes `</style` sequences to `<\/style` so stylesheets
  cannot prematurely close the `<style>` element.
- On Unix, output writes use `O_NOFOLLOW` to refuse symlink targets. For
  `--open`, temp directories are created with mode `0700` owned by the current
  user, output files are written with mode `0600`, and shell metacharacters
  and control characters in temp output filenames are replaced with `_`.
- File-manager integration is strictly **per-user** (no admin rights, no
  HKLM writes on Windows) and reversible via `--uninstall-file-manager`.
- Browser launches on Windows use the `ShellExecuteW` API directly rather
  than `cmd /C start`, so shell metacharacters in file paths are never
  interpreted as commands.
- On Android, the app requests no Internet permission, blocks WebView network
  loads as well as direct file/content URI access, caps document reads at
  16 MB, and always sanitizes HTML (no `--unsafe-html` option).

Supported version: the latest release. There are no security backports to
older versions.
