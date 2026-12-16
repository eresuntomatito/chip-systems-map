#!/usr/bin/env python3
"""Edit a map in a spreadsheet (Excel, Google Sheets, Numbers) instead of JSON.

    python3 scripts/sheet.py export maps/<map> [folder]   write the map as CSV files
    python3 scripts/sheet.py import maps/<map> [folder]   read them back into the map's JSON

The folder defaults to maps/<map>/sheet/. One CSV per table, so each can be a tab:

    sources.csv        one row per source
    nodes.csv          one row per node (structural nodes and causal variables)
    relationships.csv  one row per structural relationship
    causal.csv         one row per causal link (polarity + or -)
    loops.csv          one row per loop; `links` lists its causal link ids in order, separated by spaces
    evidence.csv       one row per piece of evidence; `target` is the id of the node, relationship,
                       causal link, loop or constraint it supports

Import is a merge by id: a row updates the object with the same id (fields the sheet does not
cover, such as constraints or `perspective`, are kept), a new id adds an object, and an id missing
from the sheet removes it. A CSV you leave out is not touched; if evidence.csv is present, it
replaces all evidence. Run scripts/build.py afterwards: it validates everything.
Standard library only. Files are UTF-8 with a byte-order mark so Excel opens accents correctly.
"""
import csv, json, sys
from pathlib import Path

TABLES = {
    "sources": ["id", "title", "publisher", "authors", "date", "kind", "url", "pdf_url", "get", "share", "org", "note"],
    "nodes": ["id", "label", "type", "column", "band", "region", "chokepoint", "desc", "insight"],
    "relationships": ["id", "from", "to", "rel", "desc"],
    "causal": ["id", "from", "to", "polarity", "delay", "contested"],
    "loops": ["id", "type", "name", "archetype", "links", "story"],
}
EVIDENCE = ["target", "source", "claim", "quote", "confidence"]
GRAPH_KEY = {"nodes": "nodes", "relationships": "edges", "causal": "causal", "loops": "loops"}
BOOLS, INTS = {"chokepoint", "delay", "contested"}, {"column"}


def cell(field, value):
    if field == "links":
        return " ".join(value or [])
    if isinstance(value, bool):
        return "true" if value else ""
    return "" if value is None else str(value)


def parse(field, text):
    text = (text or "").strip()
    if field == "links":
        return text.split()
    if field in BOOLS:
        return text.lower() in {"true", "yes", "1", "x", "y"}
    if field in INTS and text:
        return int(float(text))
    return text


def write(path, header, rows):
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return [r for r in csv.DictReader(f) if any((v or "").strip() for v in r.values())]


def load(map_dir):
    g = json.loads((map_dir / "data" / "graph.json").read_text(encoding="utf-8"))
    s = json.loads((map_dir / "data" / "sources.json").read_text(encoding="utf-8"))
    return g, s


def export(map_dir, out):
    g, sources = load(map_dir)
    out.mkdir(parents=True, exist_ok=True)
    objs = {"sources": sources, **{t: g.get(k, []) for t, k in GRAPH_KEY.items()}}
    for table, header in TABLES.items():
        rows = [[cell(h, o.get("edges") if h == "links" else o.get(h)) for h in header] for o in objs[table]]
        write(out / f"{table}.csv", header, rows)
    ev = [[o["id"], e.get("source"), e.get("claim"), e.get("quote"), e.get("confidence")]
          for k in ("nodes", "edges", "causal", "loops", "constraints") for o in g.get(k, []) for e in o.get("evidence", [])]
    write(out / "evidence.csv", EVIDENCE, ev)
    print(f"Wrote {len(TABLES) + 1} CSV files to {out}. Edit them, then: python3 scripts/sheet.py import {map_dir} {out}")


def merge(old, rows, header):
    """Merge rows into objects by id; fields the sheet doesn't cover are kept."""
    before = {o["id"]: o for o in old}
    result = []
    for r in rows:
        o = dict(before.get(r["id"].strip(), {}))
        for h in header:
            if h not in r:
                continue
            v = parse(h, r[h])
            key = "edges" if h == "links" else h
            empty = v is False or v == "" or v == []
            if empty and h != "links":
                if o.get(key):            # the sheet cleared it
                    o.pop(key)
                # else: keep an existing empty value ("" or false) as it was
            else:
                o[key] = v
        o.setdefault("evidence", before.get(o["id"], {}).get("evidence", []))
        result.append(o)
    return result


def import_(map_dir, src):
    g, sources = load(map_dir)
    changed = []
    for table, header in TABLES.items():
        p = src / f"{table}.csv"
        if not p.exists():
            continue
        rows = read(p)
        if table == "sources":
            sources = merge(sources, rows, header)
            for s in sources:
                s.pop("evidence", None)
        else:
            k = GRAPH_KEY[table]
            g[k] = merge(g.get(k, []), rows, header)
            if table == "nodes":
                for n in g[k]:
                    n.setdefault("evidence", [])
        changed.append(table)
    p = src / "evidence.csv"
    if p.exists():
        by = {}
        for r in read(p):
            item = {"source": r["source"].strip(), "claim": r["claim"].strip(), "quote": r["quote"].strip(),
                    "confidence": r["confidence"].strip() or "medium"}
            by.setdefault(r["target"].strip(), []).append(item)
        for k in ("nodes", "edges", "causal", "loops", "constraints"):
            for o in g.get(k, []):
                if k == "nodes" or o["id"] in by or "evidence" in o:
                    o["evidence"] = by.pop(o["id"], [])
                if k == "loops" and not o["evidence"]:
                    o.pop("evidence")
        if by:
            sys.exit(f"evidence.csv: unknown targets {sorted(by)}. Nothing was written.")
        changed.append("evidence")
    if not changed:
        sys.exit(f"No CSV files found in {src}.")
    (map_dir / "data" / "graph.json").write_text(json.dumps(g, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (map_dir / "data" / "sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Imported {', '.join(changed)}. Now run: python3 scripts/build.py {map_dir}")


def main():
    if len(sys.argv) not in (3, 4) or sys.argv[1] not in ("export", "import"):
        sys.exit(__doc__)
    map_dir = Path(sys.argv[2]).resolve()
    folder = Path(sys.argv[3]).resolve() if len(sys.argv) == 4 else map_dir / "sheet"
    (export if sys.argv[1] == "export" else import_)(map_dir, folder)


if __name__ == "__main__":
    main()
