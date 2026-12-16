#!/usr/bin/env python3
"""Fails if git tracks (or has staged) the PDF or text of a source that is not marked
"share": "public". Runs in the build, in CI, and works as a git pre-commit hook:

    ln -s ../../scripts/check_private.py .git/hooks/pre-commit
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def registry(folder):
    """Source registry that owns a sources/ folder: the map's data/sources.json, or learn/sources.json."""
    reg = folder.parent / ("sources.json" if folder.parent.name == "learn" else "data/sources.json")
    return {s["id"]: s for s in json.loads(reg.read_text(encoding="utf-8"))} if reg.exists() else {}


def leaks():
    try:
        files = subprocess.run(["git", "ls-files", "--cached", "--", "maps/*/sources/*", "learn/sources/*"],
                               cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        return []   # not a git checkout: nothing can leak
    out, cache = [], {}
    for f in files:
        p = ROOT / f
        if p.parent.name not in ("pdf", "text", "inbox", "rejected") or p.name == ".gitkeep":
            continue
        folder = p.parent.parent
        reg = cache.setdefault(folder, registry(folder))
        src = reg.get(p.stem)
        if p.parent.name in ("inbox", "rejected") or not src or src.get("share") != "public":
            out.append(f)
    return out


if __name__ == "__main__":
    bad = leaks()
    for f in bad:
        print(f"PRIVATE FILE IN GIT: {f}  (mark its source \"share\": \"public\" only if its licence allows; otherwise: git rm --cached '{f}')")
    sys.exit(1 if bad else 0)
