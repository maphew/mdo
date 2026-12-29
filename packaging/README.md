# Package Manager Manifests

This directory contains packaging and store-submission material for the
desktop CLI and Android app.

## Release Used

The current manifests target `v0.6.2`:

| asset | sha256 |
|---|---|
| `mdo-android-arm64.aab` | `f4923a48937d7cb1019f9ecdba6926c39bfb0750be49e18646ca0c030eb4e7d3` |
| `mdo-android-arm64.apk` | `fd241da12a97ce404a50bdc81e8da8dd628dbb8720784b58d29279782957b959` |
| `mdo-universal-apple-darwin.tar.gz` | `abd31fc87f5d20c8de30f1683d0703ac5c81e5a8e640578031bbe0f2468d2957` |
| `mdo-x86_64-unknown-linux-gnu.tar.gz` | `5eb7a8874bb84cf3b85f7d272cbc721ce7eff18def3c830262c3c8d450aa9c76` |
| `mdo-x86_64-pc-windows-msvc.zip` | `68a8b8043428bc2ff9943de500e9fcf46069515a6891683ee87a7b9bfdde7581` |

These hashes are taken from the published release's `SHA256SUMS` asset. The
versioned downloads are publicly available at:

```text
https://github.com/maphew/mdo/releases/download/v0.6.2/<asset>
```

## Layout

- `homebrew/mdo.rb` - formula for a Homebrew tap
- `winget/Maphew.Mdo/0.6.2/` - WinGet package manifests
- `scoop/mdo.json` - Scoop bucket manifest
- `fdroid/` - proposed F-Droid build metadata and submission notes
- `google-play/` - Play Console checklist and data-safety answers

When cutting a new release, update the version, URLs, and hashes from that
release's `SHA256SUMS` asset. Releases after `v0.6.2` publish
`mdo-x86_64-unknown-linux-musl.tar.gz` instead of
`mdo-x86_64-unknown-linux-gnu.tar.gz`, so switch the Linux URL in
`packaging/homebrew/mdo.rb` to `-musl` on the next release refresh.
