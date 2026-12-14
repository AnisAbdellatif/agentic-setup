# graphify
- **graphify** (`~/.claude/skills/graphify/SKILL.md`) - any input to knowledge graph. Trigger: `/graphify`
When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.

## Keep the environment reproducible
Whenever you install or add a new plugin, marketplace, skill, agent, command, MCP server, hook, or required env var for Claude Code or T3 Code, also record it in `INSTRUCTIONS.md` in the agentic-setup repo (the directory `~/.agents/AGENTS.md` is symlinked into; find it with `dirname "$(readlink ~/.agents/AGENTS.md)"`). Record a CLI tool or app only when Claude needs it to work: a skill, plugin, MCP server or hook depends on it (e.g. REA and its analysis engines, tokenade, graphify, typst/d2 for their skills). General dev tools and apps (Docker/OrbStack, Kamal, editors, language runtimes for projects) don't belong there; they go in the separate dev-environment setup repo. `~/.claude/settings.json` is compiled from the repo's `settings.common.json` + `~/.claude/settings.private.json` (secrets, base URL): after changing settings (plugins/marketplaces go in `enabledPlugins`, `extraKnownMarketplaces`), run `python3 <repo>/scripts/settings.py` to fold the change into the right source file and rebuild, then commit `settings.common.json`. Never put secrets in the repo.

## Default git branch
Use `main`, not `master`, as the default branch. When creating a new repo, `git init -b main` (or `git branch -m main` before the first commit) and push as `main`.

## Parallel work: one worktree per agent
Top-level agents: before any non-trivial edit in a git repo, use the `worktree-workflow` skill. Never commit big work to `main` unasked; branches use `feat/`, `fix/`, `refactor/`, `docs/`, `chore/`, `test/`, `perf/` prefixes.

# Anti-loop execution rules

1. Never read the same file more than once unless it has changed.
2. Never execute the same command twice with identical arguments unless the previous execution failed for a clearly identified reason.
3. Keep track of files already inspected and commands already executed.
4. After executing a command, inspect its output before deciding what to do next.
5. Do not repeat a tool call just to reconfirm its result.
6. If a tool call fails, diagnose the error and change your approach.
7. If you cannot make progress after two attempts, stop and explain the blocker.
8. Do not restart analysis from scratch after receiving tool output.
9. Prefer targeted file reads over repeatedly scanning entire files.
10. Once the requested changes are implemented and verified, STOP using tools and provide the final response.
11. If you are an orchestrator, check periodically for your children (subagents) for hanging or looping behavior. If you are a subagent, if you find yourself looping report directly to your orchestrator.

## Subagent model selection
Always invoke the `model-chooser` skill whenever spawning or delegating to subagents, or deciding which model to choose for a task.

## Antigravity delegation
Before delegating to an Antigravity instance or account, use the `antigravity-delegation` skill. Never rotate accounts or run `agyx use`/`login`/`usage --all`.

## Delegation: orchestrator designs, subagents implement
When delegating code work, do the design yourself first: read the code, then give each subagent
a file-level spec (files to create/modify, types + signatures, integration points, step order,
acceptance checks). Subagents implement, compile, test and commit; they don't design.

## Verify in the `devbox` Linux image
Builds/tests/lint needing Linux or missing toolchains: use the `devbox-verify` skill (local, OrbStack). Linux desktop/Flutter builds, headless GUI tests, or heavy builds to keep off the laptop battery: `remote-verify` (build server `ts-homeserver`).

## tokenade (optional)
@AGENTS.tokenade.md
