# Optional extras

Referenced from `INSTRUCTIONS.md` (component `extras`).

## Firmware analysis tools
`brew install squashfs sevenzip` (unsquashfs for Buildroot rootfs, 7zz for ext2/ext4). Extract squashfs onto a case-sensitive APFS image (`hdiutil create -fs "Case-sensitive APFS"`), since macOS's default FS drops case-colliding files.

## Rust build cache
`~/.cargo/config.toml`: `[build] target-dir = "$HOME/.cache/cargo-target"` (write the absolute path) so every project and git worktree shares one `target`. Concurrent cargo builds serialize on its lock. Prune with `cargo install cargo-sweep && cargo sweep --time 14 ~/.cache/cargo-target`.

## Shared dev caches (worktrees)
Agents work in many git worktrees, so set up shared caches for the dev tools a machine uses, to avoid a copy per worktree. Check each tool's current config before writing; skip tools that are not installed.
- Rust: see above (`target-dir`).
- Node: use pnpm (one content-addressable store, hard links) or set a shared package cache (`npm config set cache ~/.cache/npm`, yarn `cacheFolder`); `node_modules` itself stays per worktree.
- Flutter/Dart: shared `PUB_CACHE` (default `~/.pub-cache`) and Gradle `~/.gradle`; leave both at defaults.
- Python: `uv` shared cache (`UV_CACHE_DIR`, default `~/.cache/uv`); pip's default cache is shared.
- Go: `GOMODCACHE`/`GOCACHE` are already global.
- Other tools: find their cache dir setting and point it at `~/.cache/<tool>`.
Record what was configured here.
