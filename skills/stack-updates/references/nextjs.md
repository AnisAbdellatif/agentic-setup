---
tech: nextjs
kind: library
verified_version: 16.2.9
verified_on: 2026-12-06
sources:
  - https://github.com/vercel/next.js/blob/v16.2.9/docs/01-app/02-guides/upgrading/version-16.mdx
  - https://github.com/vercel/next.js/blob/v16.2.9/docs/01-app/03-api-reference/01-directives/use-cache.mdx
---

# Next.js 16.2.9 (seed, from Context7 `/vercel/next.js/v16.2.9`)

## New since 15
- `cacheComponents: true` (top-level `next.config.ts`) replaces the experimental caching/PPR flags; use the `'use cache'` directive at component/function level to cache output keyed by serialized props. (version-16.mdx, use-cache.mdx)
- Codemod: `npx @next/codemod@canary upgrade latest` handles Turbopack config, `next lint` → ESLint CLI, `middleware` → `proxy`, dropping `unstable_` prefixes of stabilized APIs. (version-16.mdx)

## Deprecated → use instead
- Sync access to `cookies()`, `headers()`, `draftMode()`, `params`, `searchParams` → **removed**, `await` them. (version-16.mdx)
- `middleware` → `proxy` (file/convention rename). (version-16.mdx)
- `experimental.serverComponentsExternalPackages` → `serverExternalPackages`; `bundlePagesExternals` → `bundlePagesRouterDependencies`. (version-15.mdx)
- `unstable_*` stabilized APIs → drop the prefix; `experimental_ppr` segment config removed → `cacheComponents`.

## Gotchas
- Seed only: not yet checked against the 16.x release notes (`gh api repos/vercel/next.js/releases`). Refresh before relying on minor-version details.

## Open questions
- Exact `proxy` file name/export signature: verify with `ctx7 docs /vercel/next.js/v16.2.9 "proxy.ts"`.
