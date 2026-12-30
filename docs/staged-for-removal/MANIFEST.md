# Staged for Removal Manifest

Files in this directory did not meet the documentation evidence bar (backed by observed behavior or live, used code) or were superseded by a consolidated canonical doc. They are staged here rather than silently deleted so reviewers can inspect or rescue them before final deletion.

| Staged file | Original path | Date staged | Reason and missing evidence | Canonical replacement | Rescue criteria |
| --- | --- | --- | --- | --- | --- |
| `v0.6.0.md` | `docs/release-notes/v0.6.0.md` | `2026-12-30` | Lines 76-211 are a one-time pre-merge maintainer runbook referencing `#23`, `#26`, and stack labels "PR 2" to "PR 6" with stale present-tense claims ("branch `v0.6/release-prep` (PR #26)", "The documented `cargo install mdo-cli` channel currently stops at 0.3.0"); v0.6.1-v0.6.3 have no `docs/release-notes/` files; `scripts/build-docs.py` was accidentally publishing this internal runbook to GitHub Pages. | `CHANGELOG.md` (`0.6.0` section) and the published GitHub Release `v0.6.0` | Restore only if the project adopts per-release Markdown notes under `docs/release-notes/` for all releases (v0.6.0+) and strips internal pre-merge PR runbooks from public notes. |
