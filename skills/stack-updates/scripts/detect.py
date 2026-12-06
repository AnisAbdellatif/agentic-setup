#!/usr/bin/env python3
"""List techs+pinned versions in a project and whether references/<tech>.md is fresh."""
import json, re, sys, tomllib
from datetime import date
from pathlib import Path

REF = Path(__file__).resolve().parent.parent / "references"
STALE_DAYS = 45
root = Path(sys.argv[1] if len(sys.argv) > 1 and "=" not in sys.argv[1] else ".")
found = {}

ALIAS = {"next": "nextjs", "node": "nodejs"}  # package name -> reference file

def add(tech, ver):
    tech = tech.lower().replace(".", "")
    found[ALIAS.get(tech, tech)] = re.sub(r"^[\^~>=<v\s]+", "", str(ver)).strip() or "?"

pj = root / "package.json"
if pj.exists():
    d = json.loads(pj.read_text())
    deps = {**d.get("dependencies", {}), **d.get("devDependencies", {})}
    for k in ("next", "react", "vue", "svelte", "typescript", "vite", "tailwindcss", "astro", "nuxt", "express"):
        if k in deps: add(k, deps[k])
    if "engines" in d and "node" in d["engines"]: add("node", d["engines"]["node"])
pp = root / "pyproject.toml"
if pp.exists():
    d = tomllib.loads(pp.read_text())
    if rp := d.get("project", {}).get("requires-python"): add("python", rp)
    for dep in d.get("project", {}).get("dependencies", []):
        m = re.match(r"([A-Za-z0-9_.-]+)\s*[=<>~!]*\s*([\d.]*)", dep)
        if m and m[1].lower() in ("django", "fastapi", "flask", "pydantic", "sqlalchemy"): add(m[1], m[2] or "?")
ct = root / "Cargo.toml"
if ct.exists():
    d = tomllib.loads(ct.read_text())
    if ed := d.get("package", {}).get("edition"): add("rust", f"edition {ed}")
    else: add("rust", "?")
gm = root / "go.mod"
if gm.exists():
    if m := re.search(r"^go\s+([\d.]+)", gm.read_text(), re.M): add("go", m[1])
for a in sys.argv[1:]:  # manual overrides: tech=version
    if "=" in a: add(*a.split("=", 1))

print(f"{'tech':<14}{'pinned':<16}{'verified':<12}status")
for tech, pinned in sorted(found.items()):
    f = REF / f"{tech}.md"
    if not f.exists():
        print(f"{tech:<14}{pinned:<16}{'-':<12}missing"); continue
    fm = dict(re.findall(r"^(\w+):\s*(.+)$", f.read_text().split("---")[1], re.M))
    vv, von = fm.get("verified_version", "?"), fm.get("verified_on", "")
    age = (date.today() - date.fromisoformat(von)).days if von else 9999
    major = lambda v: re.match(r"\D*(\d+)", v)[1] if re.match(r"\D*(\d+)", v) else v
    ok = age <= STALE_DAYS and (pinned == "?" or major(vv) == major(pinned) or major(vv) > major(pinned))
    print(f"{tech:<14}{pinned:<16}{vv:<12}{'ok' if ok else 'stale'}")
