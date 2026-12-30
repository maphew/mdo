# Maintaining mdo

Maintainer-facing procedures: releases, packaging, the docs site, and public
metrics. Users never need this page.

## Pre-PR checks

`scripts/preflight.sh` mirrors the CI check job and adds the checks CI cannot
see (Cargo/Android/CHANGELOG version agreement, `.beads/issues.jsonl` not
dirty). It also runs `scripts/check-docs.py` for CLI help freshness,
`README.html` freshness, local Markdown links, and `DOC_INVENTORY.md` coverage.
`--full` adds the RustSec audit, crate packaging, and the Android
build/lint. Do not use `bd preflight` in this repository: it is hardcoded to a
Go/Nix toolchain with no configuration surface, so it reports inapplicable
failures and vacuously passes others.

## Releases

GitHub releases are published from this repository by
`.github/workflows/release.yml`. Push a version tag such as `v0.6.3` to build
Linux, macOS, Windows, and signed Android packages and publish them to a
GitHub Release. The workflow can also be run manually with an existing tag via
**Actions → Release → Run workflow**.

The release workflow keeps repository access read-only for build jobs and
grants `contents: write` only to the final release-publishing jobs. The macOS
universal build and publish (`macos-build` and `publish-macos`) run
independently from the Linux, Windows, and Android release path so macOS runner
queue timeouts do not delay publishing those assets. If macOS times out,
backfill it later via `gh run rerun <run-id> --failed` or
**Actions -> Release -> Run workflow** with `macos_only` checked (`macos_only`
targets an existing release and fails closed if none exists yet). GitHub
Actions are pinned to commit SHAs, with Dependabot configured to propose
updates.

Release checklist:

1. Update `CHANGELOG.md`: move **Unreleased** items under the new version
   heading with the release date.
2. Bump `version` in `Cargo.toml` (and let `Cargo.lock` update by building,
   e.g. `cargo check`).
3. Set Android's literal `versionName` and monotonically increasing
   `versionCode` in `android/app/build.gradle`, and add
   `android/fastlane/metadata/android/en-US/changelogs/<versionCode>.txt`.
   Confirm both Cargo and Android versions match the `vX.Y.Z` tag you're about
   to create.
4. Run the quality gates: `scripts/preflight.sh --full` covers formatting,
   Clippy, Rust and Python tests, crate packaging, the RustSec audit, version
   consistency, and the Android build/lint in one pass.
5. Verify the crate payload: `cargo publish --locked --dry-run`.
6. Commit the release changes (`CHANGELOG.md`, `Cargo.toml`, `Cargo.lock`,
   `android/app/build.gradle`, and the Android changelog entry)
   and push the commit, confirming `git status` is clean before tagging — a
   tag records whatever commit `HEAD` points to, so uncommitted or unpushed
   edits are silently left out of the release.
7. Tag and push: `git tag vX.Y.Z && git push origin vX.Y.Z`.
8. Publish the crate from that clean release commit: `cargo publish --locked`.
9. After both publish jobs (`publish` and `publish-macos`) finish, refresh the
   package manifests (below) with the new version, URLs, and finalized
   `SHA256SUMS` hashes.

The crates.io package is `mdo-cli` (the `mdo` crate name was taken); the
installed binary is `mdo`. Crates.io publishing is authenticated separately
and is not performed by the GitHub Release workflow.

### Android release signing

The release workflow can add a signed ARM64 APK and signed Android App Bundle
to each GitHub Release. It remains safely disabled until these repository
secrets exist:

- `ANDROID_KEYSTORE_BASE64`
- `ANDROID_KEYSTORE_PASSWORD`
- `ANDROID_KEY_ALIAS`
- `ANDROID_KEY_PASSWORD`

After the secrets are configured, set the repository variable
`ANDROID_RELEASE_SIGNING_ENABLED` to `true`. The workflow reconstructs the
keystore only in the runner's temporary directory, verifies both signatures,
and publishes `mdo-android-arm64.apk` and `mdo-android-arm64.aab` alongside
the desktop archives. Never commit the keystore or its passwords.

Use a long-lived key (at least 25 years), keep an offline backup, and use Play
App Signing with this key as the upload key. The APK published on GitHub must
keep using the same signing key for Android to accept in-place updates.

Detailed store preparation and the current human-owned steps are in
[`packaging/google-play/README.md`](https://github.com/maphew/mdo/blob/main/packaging/google-play/README.md) and
[`packaging/fdroid/README.md`](https://github.com/maphew/mdo/blob/main/packaging/fdroid/README.md).

## Package-manager manifests

`packaging/` contains starter manifests that install the `mdo` executable
from GitHub Release assets:

- `packaging/homebrew/mdo.rb` — formula for a Homebrew tap
- `packaging/winget/` — WinGet package manifests
- `packaging/scoop/mdo.json` — Scoop bucket manifest
- `packaging/fdroid/` - proposed F-Droid build metadata and submission notes
- `packaging/google-play/` - Play Console checklist and data-safety answers

See [`packaging/README.md`](https://github.com/maphew/mdo/blob/main/packaging/README.md)
for the currently targeted release and hashes. When cutting a new release,
update the version, URLs, and hashes from that release's `SHA256SUMS` asset
before submitting to a tap, bucket, or the WinGet repository.

## Docs site

The GitHub Pages site is the `docs/` directory, deployed by
`.github/workflows/pages.yml` on every push to `main`. The workflow builds
mdo, then renders the public `docs/**/*.md` pages to HTML with
`scripts/build-docs.py` (skipping internal audit records listed below) using
mdo's out-of-the-box settings - so the site
shows the same output users get on their own machines. The one exception is
the homepage `docs/index.md`, rendered with the `--css docs/assets/site.css`
override to demo the [faux browser window](faux-browser-window.md).

Cross-page links in the Markdown sources point at `.md` files so they keep
working when the sources are browsed on GitHub; `scripts/build-docs.py`
rewrites relative `.md` links to `.html` in the generated pages so they also
resolve on the published site.

Regenerate the pages locally with:

```bash
python3 scripts/build-docs.py
```

`scripts/build-docs.py` skips `docs/DOC_INVENTORY.md` and
`docs/staged-for-removal/`, and `.github/workflows/pages.yml` removes them
before uploading the site artifact, so neither raw Markdown nor HTML for
internal audit records is published to GitHub Pages. Run
`python3 scripts/check-docs.py` (also enforced in CI and
`scripts/preflight.sh`) to verify `docs/usage.md` CLI help freshness,
`README.html` freshness, local Markdown link resolution, and
`docs/DOC_INVENTORY.md` coverage.

Generated pages are not checked in — they are gitignored and built fresh by
the Pages workflow on every deploy. The only tracked HTML under `docs/` is
the hand-written metrics pages (`docs/metrics/*.html`).

`README.html` at the repository root is a plain `mdo README.md` render kept
as an example of default output; `scripts/build-docs.py` does not touch it.
Regenerate it separately when `README.md` or `mdo` output changes, e.g.
`cargo run --quiet -- README.md`.

## Architecture decision records

Design decisions live in `docs/adr/`:

- [ADR 0001 — Rename to mdo](adr/0001-rename-to-mdo.md)
- [ADR 0002 — Distribution strategy](adr/0002-distribution-strategy.md)
- [ADR 0003 — Keep Python metrics tooling](adr/0003-keep-python-metrics-tooling.md)
- [ADR 0004 — State-aware setup launcher](adr/0004-state-aware-setup-launcher.md)

## Public metrics

`scripts/collect-metrics.py` collects passive public metrics (GitHub release
download counts, stars, crates.io downloads) into `docs/metrics/`, published
at <https://maphew.github.io/mdo/metrics/>. It runs daily from
`.github/workflows/metrics.yml`.

The collector writes only aggregate or already-public information. It does
not read local user data, runtime mdo output, server logs, IP addresses, user
agents, cookies, or unique identifiers — mdo itself has no telemetry. See the
[metrics privacy note](https://maphew.github.io/mdo/metrics/privacy.html) and
[ADR 0003](adr/0003-keep-python-metrics-tooling.md) for why this tooling is
Python.
