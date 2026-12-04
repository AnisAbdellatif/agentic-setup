# agentic-setup

A portable [Claude Code](https://claude.com/claude-code) environment, rebuilt on any macOS or Linux machine by an LLM following [`INSTRUCTIONS.md`](INSTRUCTIONS.md).

## What's in it
- `AGENTS.md`, `hooks/`, `mcp.json`: symlinked into `~/.agents/` by `scripts/install.sh`, then linked into `~/.claude/` (`CLAUDE.md`, `hooks/`, `skills/`), `~/.gemini/` (`GEMINI.md`, `config/skills`, `config/mcp_config.json`, `config/hooks.json`), and `~/.codex/AGENTS.md`. (`CLAUDE.md` in the repo symlinks to `AGENTS.md`; `agents/` and `commands/` link into `~/.claude/`.)
- `settings.common.json` plus a machine-local private settings file (credentials, never in git): compiled into `~/.claude/settings.json` by `scripts/settings.py`.
- `hooks/guard.py` (blocks force push, `--no-verify`, destructive `rm`, secret reads) and `hooks/format.py` (auto-format on edit) — shared between Claude Code and Antigravity (`hooks/antigravity.hooks.json`).
- `t3/`: config for the T3 Code desktop app.
- `.githooks/pre-commit`: gitleaks scan.
- `CLAUDE.proton-ssh.md`: optional machine-local rules for a Proton Pass SSH agent.
- `EXTRAS.md`: optional machine tweaks (firmware tools, Rust build cache, shared dev caches).

`AGENTS.md` stays lean: always-on rules only. Situational rules (worktrees, Antigravity delegation, devbox) live in skills from [AnisAbdellatif/skills](https://github.com/AnisAbdellatif/skills) that load on demand; `INSTRUCTIONS.md` section 4 installs them.

## Deploy
```
claude "Set up this machine by following https://raw.githubusercontent.com/AnisAbdellatif/agentic-setup/main/INSTRUCTIONS.md"   # add "dry run" to preview
```
The agent clones this repo to `~/dev/agentic-setup` itself and asks which components to install. Auth: export `ANTHROPIC_AUTH_TOKEN` in your shell profile, or log in via `claude`.

Verify a machine: `sh scripts/doctor.sh`.

## Make it yours
This is a personal setup. Fork it, replace the `AnisAbdellatif` URLs in `INSTRUCTIONS.md`, and edit `AGENTS.md` and `settings.common.json` to taste. Read `INSTRUCTIONS.md` before letting an agent run it: it installs plugins and tools and runs shell commands on your machine.

## Update
Edit files here (or via the symlinks), then commit. See "Maintaining this file" in `INSTRUCTIONS.md`.

## License
[MIT](LICENSE). Third-party plugins and skills it installs keep their own licenses (e.g. `academic-research-skills` is CC-BY-NC-4.0).
