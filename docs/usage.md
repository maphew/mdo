# mdo usage

Complete CLI reference and output details for `mdo`. For a quick start, see
the [README](https://github.com/maphew/mdo#readme); for desktop integration,
see [File-manager integration](file-manager-integration.md).

## CLI reference

<!-- BEGIN GENERATED: mdo --help -->
```text
A simple Rust CLI to convert Markdown to HTML5 (styled with simple.css), with optional file watching

Usage: mdo [OPTIONS] [INPUT]

Arguments:
  [INPUT]
          Input Markdown file

Options:
  -o, --output <OUTPUT>
          Output HTML file (defaults to <input>.html alongside the input, or to a temp directory when --open is used). Existing files are overwritten

  -w, --watch
          Watch the input file and re-render on every change

  -b, --bare
          Emit only the HTML fragment (no <html>, <head>, <body>, no CSS)

      --css <FILE>
          Append a custom CSS file after mdo's default styling

      --unsafe-html
          Preserve raw HTML from the Markdown source instead of sanitizing it

  -v, --verbose
          Report timing diagnostics for the render workflow (read, markdown, sanitize, assemble, write, total) on stderr. The generated HTML is unchanged

      --open
          Render to a temp directory and launch the system default browser. The source folder is left untouched unless --output is given

      --setup
          Show a first-run setup with safe next steps for new users

      --install-file-manager
          Install per-user file-manager integration for Markdown files.

          On Windows this registers Open as HTML with Explorer. On Linux this writes an XDG desktop entry and icon.

      --uninstall-file-manager
          Remove per-user file-manager integration installed by mdo

      --set-default
          When installing on Linux, make Open as HTML the default Markdown handler. Windows still requires choosing the default app interactively

  -h, --help
          Print help (see a summary with '-h')

  -V, --version
          Print version
```
<!-- END GENERATED: mdo --help -->

Running `mdo` with no arguments prints a short **Open Markdown as HTML**
landing page and exits successfully.

### Exit codes and flag rules

- **Exit `0`:** success (including the no-argument landing page, `--help`,
  `--version`, `--setup`, `--install-file-manager`,
  `--uninstall-file-manager`, and successful convert or open runs).
- **Exit `1`:** runtime failure - unreadable input or `--css` file, output
  directory creation or write failure (including refused symlink outputs on
  Unix via `O_NOFOLLOW`), temp-directory preparation failure, one-shot
  `--open` browser-launch failure (rendered HTML stays on disk and stderr
  prints its path), or file-manager integration / setup failure (including on
  unsupported platforms such as macOS).
- **Exit `2`:** CLI usage error or incompatible flag combination:
  - `--bare` with `--css`
  - `--set-default` without `--install-file-manager`
  - `--install-file-manager` with `--uninstall-file-manager`
  - `--setup`, `--install-file-manager`, or `--uninstall-file-manager`
    combined with render options or `[INPUT]`
  - render options without `[INPUT]`

## Output location

If `--output` is omitted, the output is written next to the input with the
extension changed to `.html` (e.g. `foo.md` to `foo.html`). Missing parent
directories for `--output` are created automatically. Existing files are
overwritten without prompting.

When `--open` is used without `--output`, the rendered HTML goes to a stable
location under your OS temp directory so the source folder stays clean:

```text
Windows  %TEMP%\mdo\<hash>\<name>.html
Linux    /tmp/mdo-<uid>/<hash>/<name>.html
macOS    $TMPDIR/mdo-<uid>/<hash>/<name>.html
```

Re-opening the same file overwrites the same temp output. On Unix, the temp
root and per-source directory are created with mode `0700` and owned by the
current user, `--open` output files are written with mode `0600`, and all
writes use `O_NOFOLLOW` to refuse symlink targets. Shell metacharacters and
control characters in the temp filename stem are replaced with `_` (falling
back to `document.html` if nothing else remains).

A `<base href="file:///...">` tag pointing at the source folder is
automatically injected whenever the output directory already exists and differs
from the source directory (always true for `--open`, because the temp directory
is created first, and for `--output` into an existing directory; tracked in
bead `mdo-5l7` for newly created `--output` parent directories), so relative
images and links still resolve. Reserved and non-ASCII characters (spaces, `#`,
`%`, `?`, Unicode) are percent-encoded, and Windows drive letters, UNC paths,
and `\\?\` prefixes are handled; the tag is omitted if no valid `file://` URL
can be formed.

## Examples

Convert once and exit (default - produces a styled, standalone HTML5 page
next to the input):

```bash
mdo input.md                    # writes input.html
mdo input.md -o docs/out.html   # writes docs/out.html
```

Render to a temp file and open it in your default browser (does **not**
write next to the source). This is the same path the file-manager
integration uses:

```bash
mdo --open input.md
```

Watch for changes and re-render on every save:

```bash
mdo --watch input.md
```

Emit a bare HTML fragment (useful for embedding in another template):

```bash
mdo --bare input.md
```

Append custom CSS after the built-in styles (see
[Custom CSS](custom-css.md) for details):

```bash
mdo --css my-overrides.css input.md
```

Raw HTML from the Markdown source is sanitized by default. Preserve it only
when the source is trusted:

```bash
mdo --unsafe-html input.md
```

Show timing diagnostics on stderr (the generated page is unchanged -
performance information stays in the terminal):

```bash
mdo --verbose input.md
```

## Watch mode, `--open`, and `--verbose` behavior

- **Watch mode (`--watch`):** Watches the input file's parent directory and
  filters events to the target filename so atomic editor saves (write temp
  file, then rename) keep working. Save bursts collapse with a 200 ms
  trailing-edge debounce window; sibling-file noise and read/access events
  are ignored. Watch mode stays running through transient render errors.
  (Known edge case: for a symlinked input, mdo watches the target's parent
  directory, so replacing the symlink itself is not detected.)
- **Combined `--open --watch`:** Renders immediately, opens the browser once
  if the initial render succeeds (keeping watch running even if that launch
  fails), and re-renders in place on later saves without opening extra browser
  tabs.
- **Linux browser openers:** `--open` tries `xdg-open`, `gio open`,
  `gnome-open`, `kde-open5`, `kde-open`, and `wslview` in order and waits up
  to 2 seconds to catch immediate non-zero exits (such as no configured
  browser handler).
- **Verbose timings (`--verbose`):** Prints `read`, `markdown`, `sanitize`,
  `assemble`, `write`, and `total` timings to `stderr` only (with `0.000 ms`
  for skipped stages such as `sanitize` under `--unsafe-html` or `assemble`
  under `--bare`, and `--css` read time included in `read`). With `--open`,
  it also prints browser-launch initiation time on `stderr` when the launch
  succeeds. In `--watch` mode, it reports timings for each re-render.

## First-run setup

```bash
mdo --setup
```

Interactive setup explains the render-and-open workflow and offers to install
the reversible per-user **Open as HTML** file-manager integration on Windows
and Linux.

- On **first run**, the prompt defaults to **Yes** (`[Y/n]`), without
  changing your default Markdown app.
- When mdo detects its own **existing handler registration**, it reports that
  state and defaults to **No / leave unchanged** (`[y/N]`), letting you answer
  `y` to reinstall in place.
- Typing `?`, `h`, or `help` at the prompt prints an inline explanation.
- After pressing Enter to finish, mdo renders and opens a short welcome
  sample in your browser to verify the open flow.
- When **non-interactive / piped** (stdin or stdout is not a TTY), `--setup`
  prints the welcome text and exits `0` without prompting or opening the
  welcome sample.
- On platforms **without a built-in installer** (such as macOS), interactive
  `--setup` skips the integration prompt, points to manual recipes, and still
  opens the welcome sample after Enter.

Windows and Linux release archives also include a double-clickable
`mdo-setup` launcher that opens the same guide without a terminal already
open - see [File-manager integration](file-manager-integration.md).

## Default output

The default (non-`--bare`) output is a complete HTML5 document:

- `<!DOCTYPE html>` + `<html lang="en">`
- UTF-8 charset and responsive viewport meta
- A `<meta name="generator" content="mdo <version>">` marker - the only
  provenance mdo adds; there is no visible branding, network call, or
  identifier in the page
- `<title>` chosen in this exact precedence order:
  1. Unindented scalar `title:` in YAML front matter (plain, single-quoted,
     or double-quoted; colons supported)
  2. First ATX `# ` heading outside fenced code blocks
  3. First raw HTML `<h1>...</h1>` heading outside fenced code blocks (inner
     tags stripped)
  4. Input filename stem (or `"Document"`)
- An inlined copy of [simple.css](https://simplecss.org/) inside `<style>`,
  along with GFM alert rules, on-demand syntax highlighting CSS, and the
  `.mdo-source-meta` footer rule
- A floating sun/moon button (`#theme-toggle`, top-right) for manually
  overriding the light/dark theme; it is keyboard accessible with a
  state-aware `aria-label`, follows OS theme changes until a manual choice
  is made, remembers that choice in `localStorage` when available (still
  working on `file://` pages where storage is blocked), and is hidden in
  print
- mdo's calmer default typography (`body` 1rem, `h1` 2.4rem, `h2` 2rem,
  `h3` 1.4rem) plus compact point-based `@media print` rules (`11pt` body,
  `20pt`/`15pt`/`12.5pt` headings) sourced from
  [`assets/mdo-default-typography.css`](https://github.com/maphew/mdo/blob/main/assets/mdo-default-typography.css)
- Optional custom CSS from `--css <FILE>`, appended after the built-in styles
  so your rules can override them
- Body content wrapped in `<main>`
- A restrained footer showing the source file's modification time
  (`<footer class="mdo-source-meta">Source modified: <time datetime="...">...</time></footer>`)
  with a readable UTC fallback and a small inline script to reformat it in
  the reader's local timezone and locale when JavaScript is available; it is
  omitted when the timestamp is unavailable (and hidden in print by
  simple.css)

### Markdown features and syntax highlighting

- **Extensions enabled:** tables, footnotes, task lists, strikethrough, and
  **GFM alerts** (`> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]`,
  `> [!CAUTION]`) styled with light/dark palettes that follow the theme
  toggle (and OS `prefers-color-scheme` when JavaScript is disabled). Smart
  punctuation is intentionally disabled, so ASCII dashes and quotes remain
  literal.
- **YAML front matter:** A `---` block starting on line 1, closed by `---` or
  `...` on its own line, and non-empty with a non-blank first line is hidden
  from rendered output and supplies `title:` if present. Mid-document `---`
  blocks and blocks starting with a blank line render normally as document
  content.
- **Syntax highlighting:** Fenced code blocks with a recognized language tag
  are statically highlighted at render time using bundled `syntect` themes
  (`InspiredGitHub` for light, `base16-ocean.dark` for dark), following both
  OS preference and the manual toggle. Built-in aliases map automatically:
  `sh`/`shell`/`zsh` to `bash`, `yml` to `yaml`, `csharp`/`cs` to `C#`,
  `c++` to `cpp`, `jsonc` to `json`, and `ts`/`tsx`/`typescript` to `js`.
  Highlight CSS is omitted on pages with no highlighted blocks; unknown
  languages and blocks larger than 200 KiB fall back to plain escaped code.
  Under `--bare`, highlighted blocks still emit `.mdo-highlight` /
  `.mdo-syntect-*` markup without an embedded stylesheet.
- **Sanitization:** Rendered HTML is sanitized by default via `ammonia`,
  removing active content (scripts, event-handler attributes), SVG, and
  MathML while preserving safe formatting, `class`/`id`, and disabled
  task-list checkboxes. Highlighted code spans are spliced before
  sanitization.
