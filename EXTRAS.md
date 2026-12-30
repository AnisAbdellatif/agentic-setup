# Optional extras

Referenced from `INSTRUCTIONS.md` (component `extras`).

## Firmware analysis tools
`brew install squashfs sevenzip` (unsquashfs for Buildroot rootfs, 7zz for ext2/ext4). Extract squashfs onto a case-sensitive APFS image (`hdiutil create -fs "Case-sensitive APFS"`), since macOS's default FS drops case-colliding files.

## Rust build cache
`sccache` as the cargo `rustc-wrapper`, one `target/` per project and worktree, no shared `target-dir` (parallel builds block on its lock). The exact `~/.cargo/config.toml` per OS is in the dev-setup repo, `INSTRUCTIONS.md` section 3 (Rust). Configured on the Mac and on `ts-asus-tuf`.

## Shared dev caches (worktrees)
Agents work in many git worktrees, so set up shared caches for the dev tools a machine uses, to avoid a copy per worktree. Check each tool's current config before writing; skip tools that are not installed.
- Rust: see above (`sccache`); `target/` itself stays per worktree.
- Node: use pnpm (one content-addressable store, hard links) or set a shared package cache (`npm config set cache ~/.cache/npm`, yarn `cacheFolder`); `node_modules` itself stays per worktree.
- Flutter/Dart: shared `PUB_CACHE` (default `~/.pub-cache`) and Gradle `~/.gradle`; leave both at defaults.
- Python: `uv` shared cache (`UV_CACHE_DIR`, default `~/.cache/uv`); pip's default cache is shared.
- Go: `GOMODCACHE`/`GOCACHE` are already global.
- Other tools: find their cache dir setting and point it at `~/.cache/<tool>`.
Record what was configured here.
