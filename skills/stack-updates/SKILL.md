---
name: stack-updates
description: Keep coding knowledge current for the languages/frameworks in use. Before writing or migrating code for a framework or language (React, Next.js, Python, TypeScript, Rust, Go, ...) or when asked "what's new in X", check the project's pinned versions, read the cached `references/<tech>.md` notes, and refresh them from Context7 (library docs) and GitHub releases (language changes) when stale.
---

# stack-updates

Model training data lags releases. This skill holds short per-tech notes (`references/<tech>.md`: new APIs, deprecated → replacement, gotchas) and refreshes them on demand.

## Workflow

1. Detect what the project uses and whether notes are stale:
   `python3 ~/.claude/skills/stack-updates/scripts/detect.py [dir]`
   Prints `tech  pinned  verified  status` (`ok` | `stale` | `missing`). Optional extra techs as args: `detect.py . python=3.14`.
2. For each relevant tech: `ok` → read `references/<tech>.md` and apply it. Notes override your memory where they conflict.
3. `stale`/`missing` (or the user says "refresh X") → refresh, then read:
   - **Libraries/frameworks** (Context7; `npx -y ctx7`, needs Node 22.13+; `CONTEXT7_API_KEY` raises limits):
     `npx -y ctx7 library <name> "<query>"` → pick the ID (prefer High reputation, the exact version tag if listed, e.g. `/vercel/next.js/v16.2.9`)
     `npx -y ctx7 docs <id> "migration guide upgrading from <old> to <new>, breaking changes, deprecated"`
     Run 2-3 queries: migration/breaking changes, new features, deprecations.
   - **Languages/runtimes** (Context7 is weak here): `gh api repos/<org>/<repo>/releases --jq '.[0:5][]|.tag_name+"\n"+.body'`, or the official "What's new" page via `tokenade web <url>` (Python: docs.python.org/3/whatsnew/; Rust: github.com/rust-lang/rust RELEASES.md; Go: go.dev/doc/devel/release; TypeScript: github.com/microsoft/TypeScript releases).
4. Rewrite `references/<tech>.md` (template: `references/_template.md`): only the delta since the previous `verified_version`, merged into the existing sections. Every non-obvious claim keeps a source URL. Update `verified_version` and `verified_on` (today). Keep the file under ~150 lines; drop entries older than two majors.
5. Don't trust a single source blindly: if Context7 and the release notes disagree, say so in the file under `## Open questions`.

## Rules
- Notes describe the pinned version first, latest second. Never recommend an API newer than the project's pinned version without flagging the upgrade.
- Refresh only the techs the task touches, not the whole stack.
- Don't write secrets (API keys) into references.
