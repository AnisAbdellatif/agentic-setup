# Claude Code environment setup — instructions for an LLM

You are Claude Code (or another agent) on a fresh machine. Rebuild the user's Claude Code environment from this repo. This file is the source of truth; adapt steps to the OS and to what is already installed. If the user says "dry run", only report what you would do.

## Rules
- Idempotent: inspect current state first; skip anything already done.
- Never overwrite without a backup: move `~/.claude/<item>` to `<item>.bak.<YYYYMMDD-HHMMSS>` first.
- Never write secrets into this repo. Secrets come from env vars or interactive login.
- Ask before: installing system packages, running remote install scripts (`curl | sh`), or touching anything outside this repo and `~/.claude`.
- Support macOS and Linux. Report failures plainly and continue with independent steps.
- Finish with a checklist: linked / installed / skipped / manual steps.

## Getting this repo
You may be reading this file from its raw URL (`https://raw.githubusercontent.com/AnisAbdellatif/agentic-setup/main/INSTRUCTIONS.md`) with no local checkout. The steps below need a persistent checkout (`~/.claude/*` are symlinks into it), so first: if the current directory is not a checkout of this repo and `~/dev/agentic-setup` does not exist, run `git clone https://github.com/AnisAbdellatif/agentic-setup.git ~/dev/agentic-setup` (use `git@github.com:AnisAbdellatif/agentic-setup.git` instead if the user wants to push) and treat it as "this directory" below. Never ask the user to clone it by hand.

## 0. Choose what to install (ask first)
Before touching anything, ask the user: **everything, a preset, or pick components**. Use AskUserQuestion if available, else a numbered list. Honor "dry run": print the plan for the chosen set, change nothing.
- Presets: `full` (all below), `minimal` (core only), `server` (headless Linux box: core, tokenade, goldfish, ponytail, humanizer, model-chooser, find-skills; skips desktop/Mac-only parts), `custom` (user ticks components).
- Components (id: what; needs): `core` (CLAUDE.md, agents, settings; always), `tokenade` (CLI, hooks, statusline; node), `plugin:goldfish` (bun), `plugin:ponytail` (node), `plugin:humanizer`, `plugin:academic-research-skills`, `plugin:agent-estimate` (uv), `skills-cli` (third-party skills, section 4; node), `own-skills` (AnisAbdellatif/skills, section 4; typst/d2 need brew or cargo, avdslim needs its CLI), `graphify` (uv), `rea` (node, Mac mostly), `t3-omniroute-sync` + section 5b `t3-config` (T3 Code desktop only), `proton-ssh` (`CLAUDE.proton-ssh.md`: Proton Pass SSH agent rules; ask "does this device use the Proton Pass SSH agent?", independent of OS), `extras` (`EXTRAS.md`: firmware, Rust cache, dev caches).
- Record the answer: write `~/.claude/setup-selection.json` as `{"skip": ["<id>", ...]}` listing every component NOT chosen (e.g. `"tokenade"`, `"plugin:ponytail"`). `scripts/settings.py` reads it and drops the matching hooks/statusline/plugins/marketplaces from the compiled `settings.json`. Re-run the interview any time to change it, then `python3 scripts/settings.py`.
- Skip every later step whose component is not selected, and prerequisites only needed by skipped components. Add a skipped item to `skip` rather than deleting it from the repo.

## 1. Prerequisites
New machine: suggest running https://github.com/AnisAbdellatif/dev-setup first (`INSTRUCTIONS.md` there); never execute it yourself, the user runs it. It installs every tool below (`git`, `jq`, `node`, `uv`, `bun`, `gitleaks`, `typst`, `d2`); this section then only checks they exist.
Check: `claude`, `git`, `jq`, `node`+`npm`, `uv`, `bun`, `gitleaks` (pre-commit secret scan; `brew install gitleaks` or the release binary). Report missing ones with the install hint; install via the system package manager only after asking.
- Bare machine (no `claude`/`node`): ask, then install Node >=20 (system pkg manager, `fnm`, or NodeSource on Debian) and `npm i -g @anthropic-ai/claude-code`, put the global npm bin on the non-interactive PATH (`~/.profile`, not only `.zshrc`), clone this repo, and continue. Hooks call bare `tokenade`, so it must resolve there too.
- `bun` is needed by the goldfish plugin's MCP server (https://bun.sh).
- Git default branch: run `git config --global init.defaultBranch main` (new repos use `main`, not `master`).

## 2. Link owned config into `~/.claude`
Repo path = this directory. Run `sh scripts/install.sh` (idempotent; every line starts with `ok`, `link`/`add` = wrote something, `skip`, or `SKIP` = fix by hand; a second run prints no `link`/`add`). It links `CLAUDE.md`, `agents`, `commands`, `hooks` into `~/.claude` (backing up an existing item to `<item>.bak.<ts>`), makes `CLAUDE.md` read-only, links `~/.codex/AGENTS.md` to `CLAUDE.md` when `~/.codex` exists (one rules file for Codex too), sets `core.hooksPath .githooks` (gitleaks pre-commit), creates `~/.claude/settings.private.json` (600) from the example if missing, and builds settings. One phase only: `--links-only`, `--githooks-only`, `--settings-only`. The bullets below explain what it does and what it leaves to you.
- Then `chmod 444 CLAUDE.md` (git doesn't keep it). tokenade's SessionStart `cascade_dedup` treats `~/.claude/CLAUDE.md`, `~/claude_omniroute/CLAUDE.md` and this repo's `CLAUDE.md` as separate files and strips "duplicates" from what is really one file, leaving only headings. Read-only blocks that; `chmod u+w CLAUDE.md` to edit, then `chmod 444` again. If it already happened: `git checkout -- CLAUDE.md`.
- Machine-local instructions: `CLAUDE.md` ends with `@~/.claude/CLAUDE.local.md` (a missing file is ignored). If `proton-ssh` is chosen: `ln -sfn <repo>/CLAUDE.proton-ssh.md ~/.claude/CLAUDE.local.md`. Other devices leave it absent or write their own notes there. Never put device-specific rules in `CLAUDE.md`.
- Settings are compiled, not linked: `~/.claude/settings.json` = `settings.common.json` (repo, shared) + `~/.claude/settings.private.json` (machine-specific/secret: `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_KEY`, never in git). If `~/.claude/settings.private.json` is missing, create it (`600`) from `settings.private.example.json` and ask the user for the key; move any private values out of an existing `~/.claude/settings.json` into it (back the old file up first). Then run `python3 scripts/settings.py build`.
- `python3 scripts/settings.py` (= `sync`) folds edits Claude/tools made to `~/.claude/settings.json` (plugin installs, `/config`, tokenade hooks) back into `settings.common.json` / the private file (keys already private stay private; new env vars named `*KEY*`, `*TOKEN*`, `*SECRET*`, `*PASSWORD*`, `*BASE_URL*` go private), then rebuilds. A `SessionStart` hook in `settings.common.json` runs it (plus `t3-omniroute-sync --link-only` if installed) at every session start; run it by hand to apply a change immediately. Commit `settings.common.json` afterwards. Edit the source files, not the compiled one.
- Safety layers in `settings.common.json`:
  - `permissions.deny`: `Read` of `.env*`, keys, `~/.ssh` and similar for Claude's file tools.
  - `hooks/guard.py` (PreToolUse Bash): blocks force push (`--force-with-lease` is allowed), `--no-verify`, recursive `rm` of `/` or home, `sed -i`/`--in-place` (redirects to the Edit tool; read-only `sed` and `perl -pi` stay allowed), reading secret/key files (`.env*`, `*.pem`, `~/.ssh`, `~/.aws`, …) with cat/grep/head/etc., and echoing secret env vars. Text filter, not a sandbox: there is no Bash sandbox on purpose (T3 Code Full access cannot disable it). Self-check: `python3 hooks/test_guard.py`.
  - `hooks/format.py` (PostToolUse Edit/Write): formats the edited file with the project's formatter (biome/prettier from `node_modules`, `ruff` when configured, `gofmt`, `rustfmt`). Repo-local `node_modules` tools only run for repos under a trusted root: `~/.config/claude-hooks/trusted-roots`, one path per line, default `~/dev`.
- Skills live in the shared hub: `~/.claude/skills` is a symlink to `~/.agents/skills` (`scripts/install.sh` creates it), and the repo `skills/` stays empty. Everything in section 4 under Skills CLI, plus `graphify`, `reverse-engineer-anything`, `agent-browser` and `synced`, is tool-installed, not owned by this repo.

## 3. Marketplaces and plugins
Read them from `settings.common.json` (`extraKnownMarketplaces`, `enabledPlugins`) rather than from this text, so this stays in sync:
1. For each marketplace not shown by `claude plugin marketplace list`: `claude plugin marketplace add <repo-or-url>` (github source → `owner/repo`; git source → URL).
2. For each plugin set `true` in `enabledPlugins` and not in `claude plugin list`: `claude plugin install <name>@<marketplace> --scope user`.
3. Always target `~/.claude`: run with `CLAUDE_CONFIG_DIR=~/.claude` (or unset). Inside a T3 OmniRoute session it points at `~/claude_omniroute`, and installs would land in that folder's settings instead of this repo's. Afterwards run `python3 scripts/settings.py` (pulls it into `settings.common.json`) and `t3-omniroute-sync --link-only` (section 4) so the OmniRoute folder's settings pick up the plugin.
- Current plugins: `academic-research-skills` (research/writing/review pipeline, CC-BY-NC-4.0), `goldfish` (needs `bun`), `humanizer` (blader/humanizer — install as plugin only, not also via `npx skills`, or the skill copy is shadowed), `ponytail` (DietrichGebert/ponytail; its hooks need `node` on the non-interactive PATH; 4 optional userConfig options via `/plugin configure ponytail@ponytail`), `agent-estimate` (kiloloop/agent-estimate, marketplace `agent-estimate-marketplace`; PERT time/cost estimates for agent tasks; also needs the CLI: `uv tool install agent-estimate`, check `agent-estimate --version`).

## 4. Non-plugin tools
Per tool: install, check, why.

### Skills CLI (`npx skills`; lock `~/.agents/.skill-lock.json`; not owned by this repo)
A harmless "PromptScript does not support global skill installation" error may print; the Claude Code symlink still installs. Check: each `~/.claude/skills/<name>` exists.
- Third-party, one command each: `npx skills add vercel-labs/skills --skill find-skills -g -y`; `anthropics/skills --skill frontend-design`; `vercel-labs/agent-skills --skill web-design-guidelines`; `cloudflare/security-audit-skill --skill security-audit`; `shaishavmaisuria/research-paper-lifecycle-skills --skill check-originality`; `momo2young/humanize-academic-writing --skill humanize-academic-writing`; `vercel-labs/agent-browser@derive-client` (same `npx skills add <source> [--skill <name>] -g -y` form).
- Own skills (public repo github.com/AnisAbdellatif/skills; Claude Code and T3 Code both read `~/.claude/skills`):
  `for s in typst d2 model-chooser release-pipeline avdslim site-api-client sdk-scaffold repo-audit perf-profiling antigravity-delegation worktree-workflow devbox-verify remote-verify web-to-markdown cv-design apply resume-tailor resume-ats-optimizer resume-bullet-writer master-profile-builder job-eligibility-assessor cover-letter-generator linkedin-profile-optimizer; do npx skills add AnisAbdellatif/skills --skill $s -g -y; done`
  Skip a skill if a claude.ai-synced copy is present. Without network, use the local clone: `npx skills add ~/dev/skills --skill <name> -g -y`.
  - Skill purposes: `typst` docs/compilation, `d2` diagrams, `model-chooser` subagent model selection, `release-pipeline` beta/stable release pipelines, `avdslim` Android emulator slimming, `site-api-client` private website API clients (pairs with `derive-client`), `repo-audit` multi-agent whole-repo audit, `perf-profiling` profiling method and tool catalogue, `antigravity-delegation`/`worktree-workflow`/`devbox-verify` (rules moved out of AGENTS.md so they load on demand), `remote-verify` builds/tests on the build server (needs `ts-homeserver` in `~/.ssh/config` and `~/dev/dev-setup` synced there with the `deskbox` image built: see dev-setup `docker/deskbox/README.md`), the CV skills (`apply`, `cv-design`, `resume-*`, `master-profile-builder`, `job-eligibility-assessor`, `cover-letter-generator`, `linkedin-profile-optimizer`, `web-to-markdown`) for tailored CV/cover-letter PDFs.
  - Skill dependencies: `brew install typst d2 poppler` (poppler: cv-design `--check`); `brew tap kdbhalala/avdslim https://github.com/kdbhalala/avdslim.git && brew install avdslim`; `npm i -g defuddle` (web-to-markdown); `pip3 install --user --break-system-packages reportlab pillow markdownify beautifulsoup4` (CV skills); `uvx copier --version` (sdk-scaffold; template `git clone https://github.com/AnisAbdellatif/sdk-template.git ~/dev/sdk-template` once published). Checks: `typst --version`, `d2 --version`, `avdslim version`.

### tokenade
- Install: `npm install -g @tokenade/cli`. Check: `tokenade --version`.
- Why: hooks + statusline in `settings.common.json` call it; `tokenade style auto` (default) sets terse response style; its hooks maintain the `<!-- tokenade-scaffold -->` block in `AGENTS.md`/`CLAUDE.md` (CLI usage + lean-output rules) and re-add it if removed.

### graphify
- Install: `uv tool install graphifyy`, then `graphify install --platform claude`. Check: `graphify --help`; `~/.claude/skills/graphify/SKILL.md` exists.
- Why: `/graphify` skill; writes into the repo's gitignored `skills/graphify`.

### REA
- Install: `npx -y rea-agents@6.7.0 setup --client claude_code --dry-run`, show plan, then rerun with `--yes`. Check: `claude mcp get rea`; `~/.claude/skills/reverse-engineer-anything/SKILL.md` exists.
- Why: registers the user-scope `rea` MCP server and installs the `reverse-engineer-anything` skill.

### agent-browser
- Install: `npm i -g agent-browser && agent-browser install` (downloads Chrome for Testing), then `npx skills add vercel-labs/agent-browser@agent-browser -g -y`. Check: `agent-browser --version`; `~/.claude/skills/agent-browser` exists.
- Why: browser automation CLI (CDP, accessibility-tree snapshots); the skill is a stub, usage guide via `agent-browser skills get core`. Useful for reverse engineering web UIs. Needs `node`; re-run `agent-browser install` after upgrades if Chrome is missing.

### t3-omniroute-sync
- Install: `git clone https://github.com/AnisAbdellatif/t3-omniroute-sync.git ~/dev/t3-omniroute-sync && uv tool install --editable ~/dev/t3-omniroute-sync` (editable: updates are `git -C ~/dev/t3-omniroute-sync pull`, no reinstall). If the daemon service is installed, restart it afterwards: `systemctl --user restart t3-omniroute-sync` (Linux) or `t3-omniroute-sync install-service --start` (macOS). Check: `t3-omniroute-sync --status`; `t3-omniroute-sync doctor` checks the whole chain.
- Wizard: syncs live OmniRoute `/v1/models` into T3 Code (`~/.t3/userdata/settings.json`), writes `~/claude_omniroute/settings.json` (`600`), symlinks everything in `~/claude_omniroute` to `~/.claude` (skills, commands, agents, plugins, projects/memory, history, `CLAUDE.md`, ...; only the OmniRoute `settings.json`, account files and runtime caches stay local), and copies every `~/.claude/settings.json` key except `env`/`model`/`apiKeyHelper`. `t3-omniroute-sync --link-only` re-links/re-shares without touching models.
- Optional `t3-omniroute-sync daemon` (v0.4+): re-syncs `customModels` every 10 min (writes only on change, keeps the `t3/settings.json` symlink) and serves OmniRoute quota on `http://127.0.0.1:20130/quota` for T3. Reads rules/server/keys from `~/.config/t3-omniroute-sync/daemon.json` (`600`, written by the wizard, re-read every cycle and within seconds of an edit, never written by the daemon). Service: `t3-omniroute-sync install-service --start` (section 5b).

REA analysis engines (optional; export the vars in the shell profile, `npx -y rea-agents@6.7.0 doctor` to verify):
- Hopper: `npx -y rea-agents@6.7.0 setup --client claude_code --install-hopper --yes`; first launch shows a demo/license prompt (manual).
- Ghidra 12.1.x: needs `brew install openjdk@21` (`JAVA_HOME=/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home`, on `PATH`). Download `ghidra_12.1.4_PUBLIC_*.zip` from the NationalSecurityAgency/ghidra release `Ghidra_12.1.4_build` into `~/tools`, set `GHIDRA_INSTALL_DIR=~/tools/ghidra_12.1.4_PUBLIC`. The release has no macOS arm64 decompiler: in `Ghidra/Features/Decompiler/src/decompile/cpp` run `make -j8 ghidra_opt ARCH_TYPE="-arch arm64" ADDITIONAL_FLAGS="-w"`, then copy `ghidra_opt` to `Ghidra/Features/Decompiler/os/mac_arm_64/decompile` (`chmod +x`).
- jadx (Android): download `jadx-headless-mcp-0.7.1-all.jar` from github.com/1013503897/jadx-headless-mcp release `v0.7.1` into `~/tools/jadx`, set `REA_JADX_MCP_JAR` to its path.

Optional: `eval "$(tokenade shell-init)"` in the shell rc (tokenade shell proxy) — ask first.

## 5. MCP servers (user scope)
Besides `rea` (section 4) and goldfish's (from its plugin):
- `utm` (drives UTM VMs; macOS + UTM + `uv`): `git clone https://github.com/AnisAbdellatif/utm-mcp.git ~/dev/utm-mcp && (cd ~/dev/utm-mcp && uv sync)`, then `claude mcp add --scope user utm -- uv --directory ~/dev/utm-mcp run utm-mcp`. For Windows guests build the in-guest helper once: `cargo install cargo-xwin`, then `~/dev/utm-mcp/scripts/build_helper.sh`. Per VM: stop it, call `vm_enable_qmp`, start it. Check: `claude mcp get utm` shows Connected.
- `craft-anything` (reverse-engineering toolkit; macOS app "Craft Anything" installed from the Craft launcher into `/Applications`): `ln -sf "/Applications/Craft Anything.app/Contents/MacOS/craft-anything-cli" ~/.local/bin/craft-anything-cli`, then `craft-anything-cli setup --client claude_code --dry-run`, show plan, rerun with `--yes`. It follows `CLAUDE_CONFIG_DIR`: writes the MCP entry to `$CLAUDE_CONFIG_DIR/.claude.json` and the `craft-anything` skill to `$CLAUDE_CONFIG_DIR/skills`. Check: `claude mcp get craft-anything` shows Connected. Optional engines (ghidra, adb, jadx, apktool, frida): `craft-anything-cli capabilities`. Overlaps with `rea`.

To add one:
`claude mcp add --scope user <name> ...`, secrets from env vars (e.g. `--header "Authorization: Bearer ${X_API_KEY}"`); skip with a note if the var is unset. Check `claude mcp list` first. Record new servers here.

## 5b. T3 Code config (`t3/`)
Symlink only the portable files, with T3 quit: `for f in settings.json client-settings.json keybindings.json; do ln -sf "$PWD/t3/$f" ~/.t3/userdata/$f; done` (back up any existing file first). Never sync `statev2.sqlite*`, `secrets/`, `clerk/`, `providers/`, `environment-id`, `anonymous-id`, `server-*`, `connection-catalog.json`, `desktop-*`, logs or caches. Non-secret Claude provider env vars (`ANTHROPIC_BASE_URL`, `CLAUDE_CODE_SUBAGENT_MODEL`, `CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY`, `ANTHROPIC_DEFAULT_HAIKU_MODEL`, all `sensitive: false`), custom models (`ag/*` slugs in `providerInstances.claudeAgent.config.customModels`) and `modelOrder` are stored in `t3/settings.json`. Only `ANTHROPIC_API_KEY` (`sensitive: true`) is redacted by T3 — re-enter it in T3 (Claude provider instance → environment) on each device. If T3 replaces a symlink with a regular file on save, copy it back into `t3/`.
- Prefer running `t3-omniroute-sync` (`https://github.com/AnisAbdellatif/t3-omniroute-sync`, see section 4) to set up or refresh the OmniRoute provider instance in T3 Code, pull the live model catalog, configure `~/claude_omniroute/settings.json`, and link `~/claude_omniroute/` to `~/.claude`. Set everything up in `~/.claude` only; re-run `t3-omniroute-sync --link-only` after changing `~/.claude/settings.json`.
- Optional daemon (keeps OmniRoute models fresh + shows OmniRoute quota in T3 Usage → Limits): 1) run the wizard (creates `~/.config/t3-omniroute-sync/daemon.json`), then put a manage-scope OmniRoute key in its `server.quotaKey` (the user can do this and edit the model rules in the TUI `t3-omniroute-sync config`, with live preview, test and save+sync) (a chat-only key syncs models but gets 401/403 on quota; ask the user for it, never copy it from `settings.private.json`); check with `t3-omniroute-sync daemon --once --dry-run`; 2) `t3-omniroute-sync install-service --start` (launchd agent on macOS, systemd user unit on Linux, Task Scheduler on Windows; writes and (re)starts it); log in `~/Library/Logs/t3-omniroute-sync.log`; config edits apply within seconds, no restart; verify with `t3-omniroute-sync doctor` (all ✓); 3) tell the user to add the HTTP source once in T3: Settings → Providers → Usage providers → Add HTTP source, URL `http://127.0.0.1:20130/quota`, token from `~/.config/t3-omniroute-sync/quota-token`. `t3/settings.json` goes through the `t3models` git clean filter (`.gitattributes`), which stores the generated Omniroute `customModels` as `[]`, so daemon model updates make no diffs. t3-omniroute-sync (0.6+) defines the filter in the global git config on every run (wizard, `--link-only` from the SessionStart hook, daemon), so no per-machine step; check with `git config --global --get filter.t3models.clean`. Until it has run once on a machine, git silently commits the full list.

## 6. Manual steps to tell the user
- `proton-ssh` on macOS: the Proton Pass SSH agent does not autostart. Besides the `proton-ssh-auth-sock` launchd agent (only sets `SSH_AUTH_SOCK`), add `~/Library/LaunchAgents/com.github.anisabdellatif.proton-ssh-agent.plist` (RunAtLoad, runs `~/.local/bin/pass-cli ssh-agent daemon start`, log `~/Library/Logs/proton-ssh-agent.log`), then `launchctl bootstrap gui/$(id -u) <plist>`. It exits 1 when the daemon already runs (harmless); if logged out of Proton Pass the start fails: `pass-cli login`. Ask before adding it. Linux: use a systemd user unit running the same command.
- Put the OmniRoute key in `~/.claude/settings.private.json` (`env.ANTHROPIC_AUTH_KEY`), export `ANTHROPIC_AUTH_TOKEN` in the shell profile, or log in via `claude` — never in `settings.common.json`. If an old local `settings.json` holds it, move it to the profile before linking.
- `settings.private.example.json` sets `ANTHROPIC_BASE_URL` to `http://<omniroute-host>:20128` (Tailscale): join the tailnet or edit it in the private file.
- `claude-opus-4-8` is used in `CLAUDE_CODE_SUBAGENT_MODEL`; confirm the ID is valid.
- Restart Claude Code; accept trust prompts for marketplaces/plugins.

## 7. Verify
`sh scripts/doctor.sh` (read-only; `ok`/`MISSING <what>: <fix>`/`WARN`, exits 1 if anything is missing), `tokenade health`. Then print the checklist.

## Extras
Optional machine tweaks (firmware tools, Rust build cache, shared dev caches): see `EXTRAS.md`. Record what was configured there.

## Maintaining this file
When the user adds a plugin, tool, MCP server, or secret requirement, update the matching section here. Add plugins/marketplaces to `settings.common.json` (or install them and run `scripts/settings.py`), not just here. `scripts/settings.py` normalizes tokenade absolute paths to `$HOME` / bare `tokenade` when folding edits into `settings.common.json`; still check `git diff settings.common.json` and never commit tokens or `setup-selection.json` (machine-local).
