# graphify
- **graphify** (`~/.claude/skills/graphify/SKILL.md`) - any input to knowledge graph. Trigger: `/graphify`
When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.

## Keep the environment reproducible
When you add a plugin, marketplace, skill, agent, command, MCP server, hook, or required env var for Claude Code or T3 Code, record it in `INSTRUCTIONS.md` in the agentic-setup repo (`dirname "$(readlink ~/.agents/AGENTS.md)"`). Record a CLI tool or app only if a skill, plugin, MCP server or hook needs it (e.g. REA and its engines, tokenade, graphify, typst/d2); general dev tools go in the dev-environment setup repo. `~/.claude/settings.json` is compiled from `settings.common.json` + `~/.claude/settings.private.json` (secrets, base URL): after changing settings (plugins/marketplaces go in `enabledPlugins`, `extraKnownMarketplaces`), run `python3 <repo>/scripts/settings.py`, then commit `settings.common.json`. Never put secrets in the repo.

## Default git branch
Use `main`, not `master`, as the default branch. When creating a new repo, `git init -b main` (or `git branch -m main` before the first commit) and push as `main`.

## Parallel work: one worktree per agent
Top-level agents: before any non-trivial edit in a git repo, use the `worktree-workflow` skill. Never commit big work to `main` unasked; branches use `feat/`, `fix/`, `refactor/`, `docs/`, `chore/`, `test/`, `perf/` prefixes.

# Avoiding loops

Don't repeat a tool call or command just to reconfirm a result you already have; re-read a file only when it may have changed or its content has left your context (e.g. after compaction). When something fails, diagnose it and change approach; after two failed attempts at the same step, stop and explain the blocker. Orchestrators: check subagents for hanging or looping. Subagents: if you find yourself looping, report it to your orchestrator instead of retrying.

## Subagent model selection
Always invoke the `model-chooser` skill whenever spawning or delegating to subagents, or deciding which model to choose for a task.

## Delegation: orchestrator designs, subagents implement
When delegating code work, do the design yourself first: read the code, then give each subagent
a file-level spec (files to create/modify, types + signatures, integration points, step order,
acceptance checks). Subagents implement, compile, test and commit; they don't design.

## Remote builds and runs from this Mac
- Run every compatible build and project workload on `ts-asus-tuf` over SSH: the full Android workflow (Gradle, Cargo/NDK, bindings, APKs, tests, emulators, adb), installs, codegen, format, lint, tests, app launches, servers, media generation, profiling and benchmarks. This applies to every project and delegated agent.
- Use its `devbox-linux` VM via Guestpilot or libvirt (`qemu+ssh://ts-asus-tuf/system`) only when the host cannot run a step or it specifically requires the guest.
- Keep the Mac for lightweight editing, inspection, Git, orchestration, transfers and reading results. Sync only the relevant checkout and changes. Exclude credentials, local caches and build outputs. Keep heavy artifacts remote.
- These are the only two execution targets; ignore skill or repo defaults that run locally, use local containers/VMs, or pick another host. Pass this restriction to delegates. If a target is unavailable, try the other. If neither can run a required step (including Xcode or Apple simulator work), report the gap and continue compatible checks remotely. Use another target only with explicit user authorization.

## Code & PR review scope
When asked to review a change, diff, commit, or PR:
- **Context vs. findings:** Read connected code (callers, callees, tests, config) to verify behavior, but only report primary findings that are **in, caused by, or worsened by** the change.
- **Out-of-scope / pre-existing issues:** Do not mix unrelated or pre-existing bugs into the main review findings or verdict. List them separately under `Out of scope (pre-existing)` as non-blocking, and when worthwhile offer to file a follow-up issue or open a draft PR (without creating one unasked).

## tokenade (optional)

<!-- tokenade-scaffold -->
## Explore code with the `tokenade` CLI (cheaper than reading whole files)
Use these only when you don't yet know where code lives — if you know the path, open it directly:
`tokenade map` (repo structure; `map <path>` for one subtree) · `skeleton <file…>` (signatures) · `query <symbol…>` (locate a symbol) · `impact <file…>` (dependents) · `semantic "<query>"` (search by meaning). They take MANY targets per call (`tokenade skeleton a.rs b.rs c.rs`) — batch in ONE turn.

## Reading documents & media
tokenade can read .pdf .docx .doc .xlsx .xls .xlsb .pptx .ppt .odt .ods .odp .odg .epub .rtf .fb2 .msg (and their flat-XML, macro-enabled and template variants) (extracted text), .mp4 .mkv .mov .webm .avi .mp3 .wav .m4a .flac .ogg .opus (and other common containers) (what the file is, plus a transcript when available) and .png .jpg .jpeg .gif .webp .bmp .tif .tiff .ico .tga .pnm .pbm .pgm .ppm .qoi .hdr (the text they show, when a local tesseract is installed) — your own file reader cannot. Use:
`tokenade read <file>` — the document as text
`tokenade read <file> --prompt "q1, q2"` — only the passages answering your questions; several questions in ONE comma-separated call is the CHEAPEST option in tokens spent, answering each under its own heading in ONE round-trip instead of re-sending the context once per question.

## Searching the web
`tokenade search "<query>"` — one query, fanned out across several independent search engines, merged, deduped and ranked by cross-engine agreement. Returns title/url/snippet only, so it costs a fraction of reading a results page. Add `--json` for machine-readable output.
Follow a result with `tokenade web <url>` to read the page itself.

## Fetching or searching several things
Do them in ONE call — `tokenade web <url1> <url2> …` / `tokenade search "<q1>" "<q2>" …` — they run concurrently, so you pay ONE round-trip instead of N and never re-send the context each extra turn would have re-sent.

## Compute over data with `tokenade exec`
`tokenade exec --lang python --script '<code>'` (also bash/sh/node/ruby/awk/jq/perl) runs a capped subprocess with a scrubbed env — your permissions, not a jail — and returns ONLY its stdout. Data you PIPE in reaches the script's stdin (`cmd | tokenade exec …`), so a big output is filtered where it is produced instead of entering your context. Use it to COMPUTE over data — filter/aggregate a large or structured output, pull facts across SEVERAL files, or apply one mechanical edit across many files (migration, find-replace) — in ONE script, not one command per item. It is NOT a file reader: to read content, use the parallel reads above, not `exec`. Keep scripts SHORT (aim ≤ ~20 lines): exec is for throwaway one-shot computation, not for code you will edit and iterate on — every script char is billed as output, and a long script usually means a simpler command (or a real file you Write once and run) does it cheaper. Long or quote-heavy script? `--script-file <path>` (or `--script -` on stdin) avoids shell quoting entirely.

## Keep output lean
Keep prose terse and code minimal — every token you write is billed as output.
- **Prose:** answer directly — no preamble, recap, tool-call narration, summary, or emoji. Drop articles, filler (*just/really/basically/simply*) and hedging; fragments fine; short word over long.
- **Output:** don't paste long raw output — quote the shortest decisive line. No decorative tables.
- **Code:** write the least that works; reuse before adding (`query` / `skeleton` / `impact`, stdlib, platform feature — YAGNI).
- **Verbatim:** keep code, identifiers, API/CLI names and error strings exact — never abbreviate or paraphrase. Keep the user's language.
- **Correctness first:** fix root causes not symptoms, don't downgrade the algorithm, don't guess APIs/flags/versions — verify.
- **Full prose where terseness could mislead:** security/data-loss warnings, irreversible-action confirmations, multi-step sequences.
- Applies to the subagents you spawn.
<!-- /tokenade-scaffold -->
