# mdo

**Open Markdown as HTML**

A fast lightweight command-line tool written in Rust that converts Markdown into HTML, with optional file-manager integration for immediate on-the-fly viewing. The CLI supports live watch mode to automatically re-render whenever the Markdown file is edited.

```bash
# Linux and macOS
curl -fsSL https://maphew.github.io/mdo/install.sh | sh
```

```powershell
# Windows
irm https://maphew.github.io/mdo/install.ps1 | iex
```

No Rust toolchain needed — the installer fetches and verifies the latest release binary. On Windows it updates your user `PATH`; on Linux/macOS it installs to `~/.local/bin` by default and tells you if that directory must be added to `PATH`. More options (Cargo, manual archives) in the Install section below.

| Download | Source | Package | Metrics |
|---|---|---|---|
| [GitHub Releases](https://github.com/maphew/mdo/releases) | [GitHub](https://github.com/maphew/mdo) | [crates.io](https://crates.io/crates/mdo-cli) | [Public metrics](metrics/) |

Binary: `mdo`  
Package: `mdo-cli`  
License: MIT or Apache-2.0

![A mammoth pair in a snowy prehistoric scene.](assets/mammoth-bluefinhero-1024x695.jpg)

> sample.md rendered by mdo
>
> # Release Notes Draft
>
> `mdo` turns Markdown into a standalone HTML5 document with embedded styling.
>
> ## Open in Browser
>
> - [x] Convert Markdown once and exit
> - [x] Open rendered output in the default browser
> - [ ] Publish the first independent release
>
> ## Commands
>
> | Task | Command |
> |---|---|
> | Install | Download the release binary |
> | Convert | `mdo notes.md` |
> | Open | `mdo --open notes.md` |
>
> [Open the live sample preview](assets/sample.md).

## Why mdo?

Markdown is excellent for authoring and diffs, but long files are more pleasant to read as browser-rendered HTML. Every day I read dozens to hundreds of Markdown files. Reading as rich text is smoother, calmer.

Countless Markdown-to-HTML converters are available, so why make another one and risk becoming a [xkcd:927](https://xkcd.com/927/) footnote?

I couldn't find an existing simple, fast, and self-contained solution. Everything I discovered wanted to be a full-featured editor, relied on node or python in `PATH`, or needed another runtime dependency. 

`mdo` plus file-manager integration creates disposable HTML pages quickly enough that opening Markdown can feel like opening a text file. This means fewer generated artifacts in source folders and fewer agent-workflow prompts that spend tokens asking for an HTML report.

| Goal | What it means |
|---|---|
| Fast local reading | Render and open Markdown from your desktop or shell without waiting on a runtime stack. |
| Throw-away friendly | `--open` writes to a stable temp path, so source folders stay clean by default. |
| Self-contained output | Generated pages include their own styling and work offline with no network assets. |

## Install

Start with the hosted installer unless you already use Rust. It fetches the latest GitHub Release, verifies `SHA256SUMS`, and installs `mdo` into a user-local bin directory.

### Linux and macOS

```bash
curl -fsSL https://maphew.github.io/mdo/install.sh | sh
```

Installs to `$HOME/.local/bin` by default (Linux `x86_64` static musl, macOS
universal). On Linux it also installs `mdo-setup` and registers the
**mdo Setup** application-menu entry. Set `MDO_INSTALL_DIR` first to choose
another directory.

### Windows PowerShell

```powershell
irm https://maphew.github.io/mdo/install.ps1 | iex
```

Installs Windows `x64` binaries (`mdo.exe`, `mdo-open.exe`, and `mdo-setup.exe`)
to `%LOCALAPPDATA%\mdo\bin` by default and adds that directory to your user
`PATH` when needed. After installation, double-click `mdo-setup.exe` for guided
first-time configuration.

### Android preview

The Android app is not yet available from Google Play or F-Droid. Download the
signed [`mdo-android-arm64.apk`](https://github.com/maphew/mdo/releases/latest/download/mdo-android-arm64.apk)
from the latest GitHub Release (64-bit ARM, Android 6.0 or newer). Build steps,
supported intents, limitations, and privacy details live in the
[Android guide](https://github.com/maphew/mdo/blob/main/android/README.md).

### Cargo for Rust developers

```bash
cargo install mdo-cli
mdo --version
```

Cargo builds from source, so native downloads are usually simpler for non-Rust users.

### Manual archives

Release archives and `SHA256SUMS` are available from [GitHub Releases](https://github.com/maphew/mdo/releases). Linux and Windows archives include the setup helper for guided file-manager integration.

## First-time Setup

The cautious path is built in: learn what mdo will do before changing any file-manager setting.

### Explore first

```bash
mdo --setup
mdo --help
mdo --open notes.md
```

Setup explains the render-and-open workflow, the normal convert-once command, and the reversible integration commands.

### Opt in when ready

Running `mdo` without arguments prints a short **Open Markdown as HTML** landing page and exits successfully; use `mdo --help` for the full CLI reference. Run `mdo --setup` for guided file-manager integration. On Windows and Linux, it offers to install **Open as HTML** for the current user only. On first run the default answer is **Yes**, and mdo still does not change your default Markdown app; if mdo detects its own existing registration, it defaults to **No** (leave unchanged) and lets you reinstall with **Yes**. Choose **No** to skip or run setup again later. After pressing Enter to finish setup, mdo opens a short welcome sample to verify the browser-opening flow.

On Windows, double-click `mdo-setup.exe` to open the same guided setup without a terminal; on Linux, launch **mdo Setup** from your application menu or run `mdo-setup`. Launcher details are in the [file-manager integration guide](file-manager-integration.md).

The two methods give the same results.

## Usage

By default, `mdo` cli in terminal writes a styled HTML file beside the source Markdown file. Use `--open` to render into a stable temp path and launch the default browser.

### Common commands

```bash
mdo --setup
mdo notes.md
mdo notes.md -o public/notes.html
mdo --css my-overrides.css notes.md
mdo --css restore-simple-css.css notes.md
mdo --bare notes.md
mdo --watch notes.md
mdo --open notes.md
```

### What the output includes

- HTML5 document shell with responsive viewport metadata
- Embedded simple.css plus calmer mdo heading defaults and compact print typography
- Optional `--css` overrides appended after defaults
- Release CSS to restore the vendored simple.css typography
- Tables, footnotes, task lists, strikethrough, and GFM alerts
- Static syntax highlighting for fenced code blocks (light/dark, CSS omitted when unused)
- YAML front matter (hidden from output, with `title:` used for the page title ahead of the first H1 and filename stem)
- Light/dark theme toggle in styled output (hidden in print)
- Restrained `Source modified` timestamp footer

## Imaginative Markdown + CSS

This page — including the faux browser window floating over the hero image above — is normal Markdown rendered by `mdo`, with the visual story layered on through `--css`. It is the only page on this site with custom styling; every other page is mdo's out-of-the-box output, exactly what you get on your own machine. See [Custom CSS](custom-css.md) for how `--css` works and the [faux browser window how-to](faux-browser-window.md) for how this page's hero is built.

## File Manager Integration

Open Markdown files from the desktop without leaving generated HTML beside the source file. Every integration launches the same `mdo --open` render-and-open path. Platform implementation details live in the [file-manager integration guide](file-manager-integration.md).

### Windows Explorer

```powershell
mdo-setup.exe
mdo.exe --install-file-manager
mdo.exe --uninstall-file-manager
```

- Right-click an `.md` file and choose **Open as HTML** (on Windows 11 it may be under **Show more options**), or pick **Open as HTML** from **Open with**.
- Uses `mdo-open.exe` when present beside `mdo.exe` for flash-free launches; otherwise falls back to `mdo.exe`.
- `mdo-setup.exe` and no-file `mdo-open.exe` launch guided setup in Windows Terminal (`wt`) or a plain console fallback.

See [Windows implementation details](file-manager-integration.md#windows-explorer).

### Linux File Managers

```bash
mdo-setup
mdo --install-file-manager
mdo --install-file-manager --set-default
mdo --uninstall-file-manager
```

- Adds **Open With -> Open as HTML** in XDG file managers (and sets the default Markdown handler with `--set-default`).
- The hosted installer also registers a separate **mdo Setup** menu launcher that stays installed after `mdo --uninstall-file-manager`.
- `mdo-setup` runs inline inside a terminal or opens a detected terminal emulator when launched from a GUI.

See [Linux implementation details](file-manager-integration.md#linux-file-managers).

### macOS Finder

```bash
for file in "$@"; do
  /path/to/mdo --open "$file"
done
```

- No bundled installer yet; create an Automator Quick Action that receives files in Finder.
- Add **Run Shell Script**, pass input as arguments, and use the absolute path to `mdo`.
- Save it as **Open as HTML** so Finder exposes it under Quick Actions.

Apple reference: [Quick Action workflows](https://support.apple.com/en-by/guide/automator/use-quick-action-workflows-aut73234890a/2.10/mac/15.0) and [Run Shell Script](https://support.apple.com/guide/automator/use-scripts-aut4bb6b2b4f/mac).

### Result examples

Each path below is stable for the source file, so reopening the same Markdown overwrites the same rendered page instead of accumulating generated files.

```text
Windows  %TEMP%\mdo\{hash}\notes.html
Linux    /tmp/mdo-{uid}/{hash}/notes.html
macOS    $TMPDIR/mdo-{uid}/{hash}/notes.html
```

## Project Links

Release notes, architecture decisions, source code, and package metadata are all kept in the public repository.

| Link | Destination |
|---|---|
| GitHub Releases | [github.com/maphew/mdo/releases](https://github.com/maphew/mdo/releases) |
| Public Metrics | [metrics/](metrics/) |
| Android privacy | [android-privacy.md](android-privacy.md) |
| Changelog | [CHANGELOG.md](https://github.com/maphew/mdo/blob/main/CHANGELOG.md) |
| Usage & CLI reference | [usage.md](usage.md) |
| File-manager integration | [file-manager-integration.md](file-manager-integration.md) |
| Custom CSS | [custom-css.md](custom-css.md) |
| Faux browser window how-to | [faux-browser-window.md](faux-browser-window.md) |
| Maintaining | [maintaining.md](maintaining.md) |
| Rename ADR | [adr/0001-rename-to-mdo.md](adr/0001-rename-to-mdo.md) |
| Distribution ADR | [adr/0002-distribution-strategy.md](adr/0002-distribution-strategy.md) |
| Tooling ADR | [adr/0003-keep-python-metrics-tooling.md](adr/0003-keep-python-metrics-tooling.md) |
| Setup launcher ADR | [adr/0004-state-aware-setup-launcher.md](adr/0004-state-aware-setup-launcher.md) |
| Security policy | [SECURITY.md](https://github.com/maphew/mdo/blob/main/SECURITY.md) |
| Contributing | [CONTRIBUTING.md](https://github.com/maphew/mdo/blob/main/CONTRIBUTING.md) |
| docs.rs | [docs.rs/mdo-cli](https://docs.rs/mdo-cli) |
| Issues | [github.com/maphew/mdo/issues](https://github.com/maphew/mdo/issues) |

---

mdo is dual-licensed under MIT or Apache-2.0, forked with gratitude from Hafiz Ali Raza's original Markdown-to-HTML CLI.
