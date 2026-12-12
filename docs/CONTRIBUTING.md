# Contributing to Codex Ops

[中文](贡献指南.md)

The current source is `packages/codex-ops/`; the shared Rust worker is `native/`.
Use Python 3.14, uv 0.11.32 and Rust 1.97.1 as pinned in CI. Node 24 runs repository
checks and downloads the pinned Codex host used only in integration tests.

From the repository root:

```console
npm ci --ignore-scripts
npm run check:size
cargo test --workspace --locked
cargo build --release --locked -p dsh-ops-core --bin dsh-ops-worker
cargo build --release --locked -p codex-ops-kernel --bin codex-ops-kernel
```

Copy the worker and kernel from `target/release/` to `packages/codex-ops/bin/`, retaining `.exe` on
Windows. Windows also builds the launcher with `rustc --edition 2024 -O
packages/codex-ops/runtime_bridge/shim.rs -o packages/codex-ops/bin/codex-ops-cli.exe`.
Then, from `packages/codex-ops/`:

```console
uv sync --locked
uv run --locked python -m unittest discover -s tests
```

Integration tests require the native Codex CLI/host pinned by CI. The workflow prepares
those fixtures and tests extracted packages in an isolated Codex home. Follow
`.github/workflows/ci.yml` for the complete four-platform procedure. Report passes, failures
and platform-specific skips separately. Directory mutation tests must pass on every platform.

For WSL, set `UV_PROJECT_ENVIRONMENT` outside this checkout so Linux uv does not replace
the Windows virtual environment. Preserve existing user installations when testing.

Open a linked issue, update bilingual docs and `CHANGELOG.md`, and submit the PR template.
Keep code files under 1000 lines; keep implementation slices around 1000 added lines.
Never rewrite pushed history. Old DSH sources and development snapshots are available through
Git history, not part of current builds. Required native attribution remains in LICENSE/NOTICE.

## Cargo updates

Use the root lockfile and a targeted `cargo update -p <package> --precise <version>`.
Keep shared requirements at the root and features and platform conditions in members.
Explain the security, correctness, compatibility or functional benefit in each PR.
Keep one reversible change per PR. Review cap-std and cap-fs-ext together even if
Dependabot proposes only one. Check all users for compatible types and traits.

Routine proposals wait seven days. Check compatibility manually, especially 0.x
minor and 0.0.x patch changes. For breaking or high-risk updates, review upstream
release notes, APIs, Rust 1.88 support, advisories, licenses and sources. Check the
lock diff and target features, then run the locked builds and tests above.
Preserve justified pins. New dependencies need a reason and an exact version
published at least seven days ago. Security proposals may arrive sooner.
Ask the maintainer before any exception. Never auto-merge.
