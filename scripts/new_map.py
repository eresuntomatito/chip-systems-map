#!/usr/bin/env python3
"""Creates a new map folder by copying the starter map.

Usage:  python3 scripts/new_map.py "Social media and disinformation" [slug]

Copies maps/starter/ (config, data) to maps/<slug>/, sets the new title, and
leaves the thermostat example in place so the new map builds straight away.
Then replace the example, step by step:
  1. config.json   title, headline, lede, intro, node_types, relations, layout
  2. data/sources.json   register your documents; put their PDFs in sources/pdf/
  3. data/graph.json     nodes, relationships, causal links and loops, each with evidence
  4. python3 scripts/build.py maps/<slug>     and fix what it reports
Standard library only.
"""
import json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STARTER = ROOT / "maps" / "starter"


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40] or "my-map"


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    title = sys.argv[1]
    slug = slugify(sys.argv[2] if len(sys.argv) == 3 else title)
    target = ROOT / "maps" / slug
    if target.exists():
        sys.exit(f"maps/{slug} already exists: pick another name or slug.")

    (target / "data").mkdir(parents=True)
    for f in ("graph.json", "sources.json", "glossary.json"):
        shutil.copy(STARTER / "data" / f, target / "data" / f)
    (target / "sources" / "pdf").mkdir(parents=True)
    (target / "sources" / "inbox").mkdir()
    (target / "sources" / "pdf" / ".gitkeep").touch()

    cfg = json.loads((STARTER / "config.json").read_text(encoding="utf-8"))
    cfg.update({
        "title": title,
        "headline": title,
        "meta": f"{title} · work in progress: still showing the thermostat example",
        "lede": "Replace this with one or two sentences: what the map shows and the question it answers.",
        "namespace": f"https://example.org/{slug}/",
        "featured": False,
    })
    cfg.pop("search_description", None)
    (target / "config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    g = json.loads((target / "data" / "graph.json").read_text(encoding="utf-8"))
    g["meta"]["title"] = title
    (target / "data" / "graph.json").write_text(json.dumps(g, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    print(f"Created maps/{slug}/ from the starter map.\n"
          f"Next: edit maps/{slug}/config.json, then data/sources.json and data/graph.json,\n"
          f"and run:  python3 scripts/build.py maps/{slug}\n"
          f"Open maps/{slug}/site/index.html to see it. Guide: learn/04-building-a-systems-map.md")


if __name__ == "__main__":
    main()
