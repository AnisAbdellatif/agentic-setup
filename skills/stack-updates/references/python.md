---
tech: python
kind: language
verified_version: 3.14
verified_on: 2026-12-06
sources:
  - https://docs.python.org/3/whatsnew/3.14.html
---

# Python 3.14 (seed, from the official What's New outline)

## New since 3.13
- PEP 649/749: deferred evaluation of annotations: no `from __future__ import annotations` needed; annotations evaluate lazily.
- PEP 750: template string literals (t-strings), `t"..."`, for safe interpolation/templating.
- PEP 734: multiple interpreters in the standard library (has documented limitations).

## Deprecated → use instead
- `load_module()` → `exec_module()` (pending removal in 3.15). (whatsnew 3.14, "Pending removal")
- Removals scheduled through 3.19: check the "Pending removal in Python 3.x" sections before using older stdlib APIs.

## Gotchas
- Seed only, built from section headings; the section bodies (stdlib changes, free-threading status, perf) were not read. Refresh from the full page and `gh api repos/python/cpython/tags` before relying on details.

## Open questions
- Is 3.15 already released? Check the latest tag.
