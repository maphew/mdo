# Documentation Disposition Inventory

- Last verified: `2026-12-30`
- Verified against: `71d50d9` (`origin/main`, post-v0.6.3 / PR #72)
- Scope: All tracked repository Markdown files (`*.md`) plus generated `README.html`

## Canonical seams

| Seam | Purpose | Canonical docs |
| --- | --- | --- |
| Architectural | Durable structure, decisions, packaging layout, contributor and maintainer ops | `CONTRIBUTING.md`, `docs/maintaining.md`, `docs/adr/*.md`, `packaging/README.md`, `packaging/fdroid/README.md`, `packaging/google-play/README.md`, `AGENTS.md`, `CLAUDE.md` |
| Behavioral / Contract | CLI flags, exit codes, rendering rules, CSS hooks, security model, privacy boundary, release history | `docs/usage.md`, `docs/custom-css.md`, `SECURITY.md`, `docs/android-privacy.md`, `packaging/google-play/data-safety.md`, `CHANGELOG.md` |
| User-facing | Install, quickstart, desktop integration, Android usage, how-tos, demos | `README.md` (`README.html`), `docs/index.md`, `docs/file-manager-integration.md`, `docs/faux-browser-window.md`, `docs/assets/sample.md`, `android/README.md` |

## Per-file dispositions

Dispositions: `keep`, `revise`, `consolidate`, `split`, `archive`, `stage-for-removal`.

| Path | Seam | Disposition | Canonical target / Pointer | Evidence source (CLI run, test, or live code path) | Freshness mechanism | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `README.md` | User-facing | `revise` | - | `mdo --help`, `docs/install.sh`, `docs/install.ps1`, `src/render.rs`, `src/page.rs` | `CI check: scripts/check-docs.py` (links, inventory) | Fixed stale v0.5/v0.6 status, added syntax highlighting/alerts/front matter/print summary, added installer arch and `mdo-setup` notes |
| `docs/index.md` | User-facing | `revise` | - | `mdo --setup`, `docs/install.sh`, `docs/install.ps1`, `src/render.rs`, `src/page.rs`, `docs/assets/site.css` | `CI check: scripts/check-docs.py` (links, inventory) | Fixed `withoit` typo, `--setup` default-state wording, output feature list, trimmed duplicated Android/file-manager details, added missing Project Links rows; hero image and sample blockquote preserved verbatim |
| `docs/usage.md` | Behavioral / Contract | `revise` | - | `mdo --help`, `mdo --setup`, `mdo --verbose`, `mdo --bare --css`, `src/main.rs`, `src/render.rs`, `src/page.rs`, `src/highlight.rs`, `src/watch.rs`, `src/temp_output.rs`, `src/launch.rs` | `CI check: scripts/check-docs.py` (`--help` generated block, links, inventory) | Wrapped CLI help in generated markers; added exit codes, flag rules, temp security, `<base href>`, watch debounce, opener chain, `--verbose`, setup states, `<title>` precedence, front matter, GFM alerts, syntax highlighting, print styling, source-meta script, sanitization |
| `docs/custom-css.md` | Behavioral / Contract | `revise` | - | `src/page.rs::wrap_html5`, `assets/mdo-default-typography.css`, `src/main.rs` | `CI check: scripts/check-docs.py` (links, inventory) | Fixed exact 4-layer CSS cascade order, `</style` escaping, `--bare` + `--css` exit 2, `#theme-toggle` padding reset, built-in selectors/variables, and `python3` command |
| `docs/file-manager-integration.md` | User-facing | `revise` | - | `src/file_manager.rs`, `src/bin/mdo-setup.rs`, `src/bin/mdo-open.rs`, `src/launch.rs`, `docs/install.sh` | `CI check: scripts/check-docs.py` (links, inventory) | Clarified idempotency vs `--setup` detection, Windows `mdo.ico` path and uninstall cleanup, Linux XDG vars/`mdo-setup` TTY vs emulator list/`--register-launcher-only`/Nautilus cleanup/`--set-default`/opener chain, macOS archive binaries |
| `docs/faux-browser-window.md` | User-facing | `revise` | - | `docs/index.md`, `docs/assets/site.css` | `CI check: scripts/check-docs.py` (links, inventory) | Updated hero image alt text in Step 1 to match live `docs/index.md` |
| `docs/assets/sample.md` | User-facing | `keep` | - | `docs/index.md` sample preview | `CI check: scripts/check-docs.py` (links, inventory) | Minimal sample Markdown referenced by homepage faux browser preview |
| `android/README.md` | User-facing | `revise` | - | `android/app/src/main/AndroidManifest.xml`, `android/app/src/main/java/io/github/maphew/mdo/MainActivity.java`, `src/android.rs` | `CI check: scripts/check-docs.py` (links, inventory) | Documented `ACTION_VIEW`/`ACTION_SEND` + shared plain text, full shared rendering pipeline, 16 MB limit, UTF-8 BOM stripping, `#fragment` vs external links, rotation persistence, strict offline WebView |
| `SECURITY.md` | Behavioral / Contract | `revise` | - | `src/render.rs`, `src/highlight.rs`, `src/page.rs`, `src/temp_output.rs`, `src/launch.rs`, `MainActivity.java` | `CI check: scripts/check-docs.py` (links, inventory) | Added SVG/MathML removal, highlight-before-sanitize + 200 KiB cap, `--css` `</style` escaping, Unix `O_NOFOLLOW`/`0700`/`0600`/stem sanitization, Android offline + 16 MB limits |
| `docs/android-privacy.md` | Behavioral / Contract | `keep` | - | `android/app/src/main/AndroidManifest.xml`, `MainActivity.java` | `CI check: scripts/check-docs.py` (links, inventory) | Accurate no-network, no-telemetry privacy policy matching Android implementation |
| `CHANGELOG.md` | Behavioral / Contract | `revise` | - | `git log v0.6.1..v0.6.2` (`09d1960`, `baf5d12`, `e3dda1f`), `src/highlight.rs` | `scripts/preflight.sh` (version heading check) + `scripts/check-docs.py` (links, inventory) | Added missing `syntect` syntax highlighting bullet under `0.6.2` |
| `CONTRIBUTING.md` | Architectural | `revise` | - | `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `scripts/preflight.sh` | `CI check: scripts/check-docs.py` (links, inventory) | Removed broken "v0.6 planning notes" reference, fixed stray comma, matched CI Cargo flags, clarified Linux/Windows/Android CI vs tag-triggered macOS release build |
| `docs/maintaining.md` | Architectural | `revise` | - | `.github/workflows/release.yml`, `.github/workflows/pages.yml`, `scripts/build-docs.py`, `scripts/check-docs.py`, `scripts/preflight.sh`, `packaging/` | `CI check: scripts/check-docs.py` (links, inventory) | Bumped example tag to `v0.6.3`, added Android changelog file to release checklist step 3, added `fdroid/` and `google-play/`, documented `build-docs.py` exclusions and `check-docs.py` |
| `docs/adr/0001-rename-to-mdo.md` | Architectural | `keep` | - | Historical ADR (`2026-05-21`) | Immutable record (`scripts/check-docs.py` links/inventory) | Accepted rename decision record |
| `docs/adr/0002-distribution-strategy.md` | Architectural | `keep` | - | Historical ADR (`2026-05-29`) | Immutable record (`scripts/check-docs.py` links/inventory) | Accepted distribution strategy record |
| `docs/adr/0003-keep-python-metrics-tooling.md` | Architectural | `keep` | - | Historical ADR (`2026-05-31`), `scripts/collect-metrics.py` | Immutable record (`scripts/check-docs.py` links/inventory) | Accepted Python metrics tooling record |
| `docs/adr/0004-state-aware-setup-launcher.md` | Architectural | `keep` | - | Deferred ADR (`2026-07-17`), `src/file_manager.rs`, `src/main.rs` | Immutable record (`scripts/check-docs.py` links/inventory) | Clear v0.6 deferral header accurately matches current owned-state check |
| `docs/things-tried/interactive-preview-window.md` | Architectural | `archive` | - | `git show 2ba95ed:docs/index.html`, `docs/things-tried/interactive-preview-window.css` | Immutable record (`scripts/check-docs.py` links/inventory) | Added explicit archived non-authoritative status line |
| `docs/things-tried/native-gui-first-run-onboarding.md` | Architectural | `archive` | `docs/file-manager-integration.md` | Historical note (`2026-06-17`), superseded by v0.5.0+ `mdo-setup` | Immutable record (`scripts/check-docs.py` links/inventory) | Added archived non-authoritative banner explaining v0.5.0+ changes (`--tour` to `--setup`, terminal launcher) |
| `docs/staged-for-removal/v0.6.0.md` | Architectural | `stage-for-removal` | `CHANGELOG.md` / GitHub Release `v0.6.0` | `CHANGELOG.md`, GitHub Release `v0.6.0` | `docs/staged-for-removal/MANIFEST.md` | Moved from `docs/release-notes/v0.6.0.md`; one-time pre-merge PR runbook with stale present-tense claims; excluded from Pages build and deploy |
| `docs/staged-for-removal/MANIFEST.md` | Architectural | `keep` | - | `docs/staged-for-removal/v0.6.0.md` | `CI check: scripts/check-docs.py` (staged-bin coverage) | Records staged removal metadata and rescue criteria |
| `docs/DOC_INVENTORY.md` | Architectural | `keep` | - | This audit | `CI check: scripts/check-docs.py` (inventory coverage) | Canonical per-file disposition inventory |
| `packaging/README.md` | Architectural | `keep` | - | `packaging/homebrew/mdo.rb`, `packaging/scoop/mdo.json`, `packaging/winget/Maphew.Mdo/0.6.2/` | Manual marker (manifest refresh tracked in `mdo-i95`) | Accurately matches committed v0.6.2 manifests and documents switching to `-musl` on next refresh |
| `packaging/fdroid/README.md` | Architectural | `revise` | - | `packaging/fdroid/io.github.maphew.mdo.yml`, tags `v0.6.1`-`v0.6.3` | `CI check: scripts/check-docs.py` (links, inventory) | Fixed stale "waiting for first tagged Android release" line; points to follow-up bead `mdo-8j1` |
| `packaging/google-play/README.md` | Architectural | `keep` | - | `android/app/build.gradle`, `android/fastlane/metadata/`, `packaging/google-play/assets/` | `CI check: scripts/check-docs.py` (links, inventory) | Accurate Play Console preparation checklist |
| `packaging/google-play/data-safety.md` | Behavioral / Contract | `keep` | - | `android/app/src/main/AndroidManifest.xml`, `MainActivity.java` | `CI check: scripts/check-docs.py` (links, inventory) | Accurate draft Play Console data safety answers |
| `AGENTS.md` | Architectural | `keep` | - | Repository conventions, `scripts/preflight.sh`, `.beads/` | `CI check: scripts/check-docs.py` (links, inventory) | Accurate repository agent instructions |
| `CLAUDE.md` | Architectural | `keep` | `AGENTS.md` | `@AGENTS.md` thin include | `CI check: scripts/check-docs.py` (links, inventory) | Compliant thin include pointing to `AGENTS.md` |
| `.agents/skills/analyzing-orb-sizing/SKILL.md` | Architectural | `keep` | - | `.agents/skills/analyzing-orb-sizing/scripts/analyze.py` | `CI check: scripts/check-docs.py` (links, inventory) | Retained per repo Beads memory (`maintainer-preference-2026-07-23-re-pr-40`) |
| `.agents/skills/beads/SKILL.md` | Architectural | `keep` | - | Beads CLI (`bd`) | `CI check: scripts/check-docs.py` (links, inventory) | Repository-installed Beads skill on `origin/main` |
| `README.html` | User-facing | `revise` | `README.md` | Generated by `mdo README.md` (`0.6.3`) | `CI check: scripts/check-docs.py` (normalized HTML diff) | Regenerated from revised `README.md` with `mdo 0.6.3` |

*(Note: 30 Markdown files are tracked after this audit - 28 original files with `docs/release-notes/v0.6.0.md` moved to `docs/staged-for-removal/v0.6.0.md`, plus `docs/staged-for-removal/MANIFEST.md` and `docs/DOC_INVENTORY.md` - plus generated `README.html`.)*

## Undocumented user-facing behaviors resolved in this audit

| Behavior | Live code evidence | Documented in |
| --- | --- | --- |
| Static syntax highlighting (`syntect`), themes, aliases, 200 KiB cap, on-demand CSS, `--bare` markup | `src/highlight.rs`, `src/render.rs` | `docs/usage.md`, `docs/custom-css.md`, `README.md`, `docs/index.md`, `CHANGELOG.md`, `SECURITY.md` |
| GFM alerts (`NOTE`, `TIP`, `IMPORTANT`, `WARNING`, `CAUTION`), CSS variables, light/dark + no-JS fallback | `src/render.rs`, `src/page.rs` | `docs/usage.md`, `docs/custom-css.md`, `README.md`, `docs/index.md` |
| YAML front matter hidden from output, `title:` precedence over H1/raw `<h1>`/filename stem, disabled smart punctuation | `src/render.rs` | `docs/usage.md`, `README.md`, `docs/index.md` |
| Compact `@media print` typography and `#theme-toggle` print hiding; 4-layer CSS cascade; `</style` escaping | `src/page.rs`, `assets/mdo-default-typography.css` | `docs/usage.md`, `docs/custom-css.md`, `README.md`, `docs/index.md`, `SECURITY.md` |
| Exit codes (`0`/`1`/`2`) and incompatible flag rules | `src/main.rs` | `docs/usage.md`, `docs/custom-css.md` |
| Unix `O_NOFOLLOW`, `0700`/`0600` temp permissions, temp stem metacharacter sanitization, `<base href>` on `-o` to different dir | `src/render.rs`, `src/temp_output.rs` | `docs/usage.md`, `SECURITY.md` |
| `--watch` parent-dir watching, 200 ms trailing debounce, sibling noise filtering, symlink edge case, `--open --watch` single launch | `src/watch.rs`, `src/main.rs` | `docs/usage.md` |
| Linux `--open` fallback opener chain (`xdg-open`, `gio open`, `gnome-open`, `kde-open5`, `kde-open`, `wslview`) and 2 s exit check | `src/launch.rs` | `docs/usage.md`, `docs/file-manager-integration.md` |
| `--verbose` stage semantics (`0.000 ms` skipped stages, `--css` in `read`, browser-launch timing, watch re-renders) | `src/main.rs`, `src/render.rs` | `docs/usage.md` |
| `--setup` state-aware defaults (`[Y/n]` vs `[y/N]`), `?`/`h`/`help`, non-TTY exit `0`, macOS interactive behavior | `src/main.rs`, `src/file_manager.rs` | `docs/usage.md`, `docs/index.md`, `docs/file-manager-integration.md` |
| `mdo-setup` inline TTY vs terminal emulator list, `--register-launcher-only`, XDG env vars, Windows `mdo.ico` and legacy cleanup, macOS archive contents | `src/bin/mdo-setup.rs`, `src/bin/mdo-open.rs`, `src/file_manager.rs`, `.github/workflows/release.yml` | `docs/file-manager-integration.md`, `README.md`, `docs/index.md` |
| Source-modified footer UTC fallback and local-time JS reformatting | `src/page.rs` | `docs/usage.md`, `docs/index.md` |
| Android `ACTION_VIEW`/`ACTION_SEND` + shared plain text, shared render pipeline, 16 MB cap, UTF-8 BOM stripping, `#fragment` vs external links, rotation persistence, strict offline WebView | `AndroidManifest.xml`, `MainActivity.java`, `src/android.rs` | `android/README.md`, `SECURITY.md` |
| Hosted installer target architectures (Linux `x86_64` musl, macOS universal, Windows `x64`) and `mdo-setup` install | `docs/install.sh`, `docs/install.ps1` | `README.md`, `docs/index.md` |

## Follow-up beads filed (out of scope for this docs pass)

- `mdo-shl` (P3): Update stale doc comments in `src/main.rs` and `src/lib.rs` (missing CLI flags in module comment; nonexistent `GLOSSARY.md` reference).
- `mdo-7il` (P3): Remove missing `/example.md` from `Cargo.toml` `package.include`.
- `mdo-4ve` (P3): Reconcile or retire legacy file-manager scripts in `scripts/` (`md.ico` vs `mdo.ico`, missing `Applications\mdo-open.exe`, missing `ApplicationName` and `SupportedTypes\.md`).
- `mdo-i95` (P2): Refresh `packaging/` manifests for `v0.6.3` (and switch Homebrew Linux URL to `-musl` once macOS universal archive is published).
- `mdo-8j1` (P3): Update `packaging/fdroid/io.github.maphew.mdo.yml` from `0.6.0-preview` to a tagged release and add phone screenshots.
- `mdo-5l7` (P2 bug): `mdo -o <new-dir>/out.html` omits `<base href>` when the output parent directory does not yet exist (`canonicalize()` runs before `create_dir_all()` in `src/render.rs::convert`).
