#!/usr/bin/env python3
"""Builds one or more systems maps. For each map folder it validates the graph
against the map's own config (node types, relations, layout), computes metrics,
checks the source PDFs, verifies quotes, maps citations, exports to RDF/Turtle,
Cypher, CSV and SQLite, and renders the interactive page.

Usage:  python3 scripts/build.py                 build every maps/*/ folder
        python3 scripts/build.py maps/chips      build one map
Standard library only.
"""
import csv, hashlib, html, json, re, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
import provenance as P
import schema_check as S
import check_private
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "viz" / "template.html"

# Set per map by use_map().
MAP = DATA = EXPORTS = PDF_DIR = None
CFG = {}
FLOW_RELS = set()   # relations through which something flows (config: "flow": true); used for downstream reach
errors, warnings = [], []


def use_map(map_dir):
    global MAP, DATA, EXPORTS, PDF_DIR, CFG, FLOW_RELS
    MAP = Path(map_dir)
    DATA, EXPORTS, PDF_DIR = MAP / "data", MAP / "exports", MAP / "sources" / "pdf"
    CFG = json.loads((MAP / "config.json").read_text(encoding="utf-8"))
    FLOW_RELS = {r for r, v in CFG.get("relations", {}).items() if v.get("flow")}
    P.configure(MAP, CFG)
    errors.clear(); warnings.clear()


LIB = ROOT / "learn"


def load():
    """The map's graph and sources, plus the shared library: sources from
    learn/sources.json that the map cites or that back the core glossary."""
    g = json.loads((DATA / "graph.json").read_text(encoding="utf-8"))
    s = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))
    for k in ("nodes", "edges", "causal", "loops", "constraints"):
        g.setdefault(k, [])
    lib = json.loads((LIB / "sources.json").read_text(encoding="utf-8")) if (LIB / "sources.json").exists() else []
    want = {e["source"] for k in ("nodes", "edges", "causal", "loops", "constraints") for o in g[k] for e in o.get("evidence", [])}
    if CFG.get("glossary_core", True):
        want |= {r["source"] for t in core_terms() for r in t.get("refs", [])}
    mine = {x["id"] for x in s}
    s += [dict(x, library=True) for x in lib if x["id"] in want and x["id"] not in mine]
    return g, s


def core_terms():
    p = LIB / "glossary.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def merged_glossary():
    """Core terms (learn/glossary.json) annotated by the map's data/glossary.json.
    A map entry with a `definition` is a term of the map's own; one without
    annotates the core term of the same name with `in_map` and `map`."""
    core = [dict(t) for t in core_terms()] if CFG.get("glossary_core", True) else []
    by_name = {t["term"].lower(): t for t in core}
    gpath = DATA / "glossary.json"
    own = []
    for t in (json.loads(gpath.read_text(encoding="utf-8")) if gpath.exists() else []):
        if "definition" in t:
            own.append(dict(t, refs=t.get("refs", [])))
        elif t["term"].lower() in by_name:
            by_name[t["term"].lower()].update({k: v for k, v in t.items() if k != "term"})
        else:
            errors.append(f"glossary: '{t['term']}' has no definition and is not a core term in learn/glossary.json")
    return core + own


# ---------------------------------------------------------------- validation
def validate(g, sources):
    src_ids = {s["id"] for s in sources}
    node_ids = [n["id"] for n in g["nodes"]]
    nodes = set(node_ids)
    if len(nodes) != len(node_ids):
        errors.append("Duplicate node ids")

    def check_ev(owner, ev, required=True):
        if required and not ev:
            errors.append(f"{owner}: no evidence")
        for e in ev:
            if e["source"] not in src_ids:
                errors.append(f"{owner}: unknown source '{e['source']}'")
            if e.get("confidence") not in {"high", "medium", "low"}:
                errors.append(f"{owner}: invalid confidence")

    # The map's config is its ontology: node types, relation types and layout lanes.
    types, rels = CFG.get("node_types", {}), CFG.get("relations", {})
    layout = CFG.get("layout", {})
    ncols, bands = layout.get("columns", 1), layout.get("bands", {})
    for n in g["nodes"]:
        check_ev(f"node {n['id']}", n.get("evidence", []), required=False)
        if n["type"] not in types:
            errors.append(f"node {n['id']}: type '{n['type']}' is not defined in config.json node_types")
        if not n.get("insight"):
            warnings.append(f"node {n['id']}: no key insight (shown in the hover tooltip)")
        if n["type"] != "variable":
            if not isinstance(n.get("column"), int) or not 0 <= n["column"] < ncols:
                warnings.append(f"node {n['id']}: column should be 0–{ncols - 1} (layout.columns in config.json)")
            if n.get("band") not in bands:
                warnings.append(f"node {n['id']}: band should be one of {sorted(bands)}")
            if not n.get("evidence") and not n.get("evidence_optional") and n["type"] != "government":
                warnings.append(f"node {n['id']}: no evidence of its own")
    for e in g["edges"]:
        if e["rel"] not in rels:
            errors.append(f"{e['id']}: relation '{e['rel']}' is not defined in config.json relations")
    for e in g["edges"] + g["causal"]:
        for end in (e["from"], e["to"]):
            if end not in nodes:
                errors.append(f"{e['id']}: unknown node '{end}'")
        check_ev(f"relationship {e['id']}", e.get("evidence", []))

    # A loop is reinforcing (R) if it has an even number of negative links,
    # and balancing (B) if odd. The validator checks this.
    causal = {c["id"]: c for c in g["causal"]}
    for loop in g["loops"]:
        chain = [causal.get(i) for i in loop["edges"]]
        if None in chain:
            errors.append(f"loop {loop['id']}: unknown link")
            continue
        for a, b in zip(chain, chain[1:] + chain[:1]):
            if a["to"] != b["from"]:
                errors.append(f"loop {loop['id']}: {a['id']}→{b['id']} does not close the chain")
        negs = sum(c["polarity"] == "-" for c in chain)
        computed = "R" if negs % 2 == 0 else "B"
        loop["computed_type"] = computed
        if computed != loop["type"]:
            errors.append(f"loop {loop['id']}: declared {loop['type']} but polarity gives {computed} ({negs} negative)")


# ---------------------------------------------------------------- metrics
def betweenness(nodes, adj):
    """Betweenness centrality (Brandes 2001), undirected graph."""
    cb = dict.fromkeys(nodes, 0.0)
    for s in nodes:
        stack, pred = [], defaultdict(list)
        sigma, dist = dict.fromkeys(nodes, 0), dict.fromkeys(nodes, -1)
        sigma[s], dist[s] = 1, 0
        q = deque([s])
        while q:
            v = q.popleft(); stack.append(v)
            for w in adj[v]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1; q.append(w)
                if dist[w] == dist[v] + 1:
                    sigma[w] += sigma[v]; pred[w].append(v)
        delta = dict.fromkeys(nodes, 0.0)
        while stack:
            w = stack.pop()
            for v in pred[w]:
                delta[v] += sigma[v] / sigma[w] * (1 + delta[w])
            if w != s:
                cb[w] += delta[w]
    n = len(nodes)
    norm = (n - 1) * (n - 2) or 1
    return {k: round(v / norm, 4) for k, v in cb.items()}  # /2 for undirected, *2 for normalisation


def metrics(g):
    struct = [n["id"] for n in g["nodes"] if n["type"] != "variable"]
    und, down = defaultdict(set), defaultdict(set)
    for e in g["edges"]:
        und[e["from"]].add(e["to"]); und[e["to"]].add(e["from"])
        if e["rel"] in FLOW_RELS:
            down[e["from"]].add(e["to"])
    bc = betweenness(struct, und)
    out = {}
    for nid in struct:
        seen, q = set(), deque([nid])
        while q:
            for w in down[q.popleft()]:
                if w not in seen and w != nid:
                    seen.add(w); q.append(w)
        out[nid] = {"degree": len(und[nid]), "betweenness": bc[nid], "downstream": sorted(seen)}
    return out


# ---------------------------------------------------------------- source PDFs
def check_pdfs(sources):
    manifest, missing = {}, []
    for s in sources:
        f = P.source_dir(s) / "pdf" / f"{s['id']}.pdf"
        if f.exists() and f.read_bytes()[:4] == b"%PDF":
            manifest[s["id"]] = {"file": f.relative_to(ROOT).as_posix() if f.is_relative_to(ROOT) else f.name,
                                 "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
                                 "bytes": f.stat().st_size}
        else:
            if f.exists():
                warnings.append(f"{f.name} exists but does not look like a PDF")
            if s.get("get") != "book" and not s.get("library"):
                missing.append(s)
    (MAP / "sources" / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")

    how = {"direct-pdf": "Direct PDF download",
           "pdf-from-landing-page": "Open the page and download the PDF it links to",
           "print-to-pdf": "Open the page and Print → Save as PDF",
           "user-provided": "Your own copy (subscription or library)",
           "book": "Book: cite by chapter; a PDF is optional"}
    lines = ["# Sources to download", "",
             "Save each file in `sources/pdf/` with the exact name shown, then re-run",
             "`python3 scripts/build.py`. The script records a SHA-256 hash of each PDF in",
             "`sources/manifest.json`, pinning the exact version that backs the map.", "",
             f"**{len(missing)}** of {len(sources)} missing.", ""]
    for s in missing:
        link = s.get("pdf_url") or s["url"]
        lines += [f"- [ ] `{s['id']}.pdf` — {s['title']} ({s['publisher']}, {s['date']})",
                  f"  - {how[s['get']]}: {link}"]
        if s.get("note"):
            lines.append(f"  - Note: {s['note']}")
    lib_missing = [x for x in sources if x.get("library") and x["id"] not in manifest and x.get("get") != "book"]
    if lib_missing:
        lines += ["", f"Also, {len(lib_missing)} sources of the shared glossary have no PDF yet. They are listed in",
                  "`learn/sources.json`; save their PDFs in `learn/sources/pdf/` so every map can verify their quotes."]
    todo = MAP / "SOURCES_TO_DOWNLOAD.md"
    if missing:
        todo.write_text("\n".join(lines) + "\n", encoding="utf-8")
    else:
        todo.unlink(missing_ok=True)   # nothing left to download: the checklist disappears
    return manifest


# ---------------------------------------------------------------- exports
def ttl_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def export_turtle(g, sources):
    L = [f"@prefix cm: <{CFG.get('namespace', 'https://example.org/map/')}> .",
         "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
         "@prefix dct: <http://purl.org/dc/terms/> .", ""]
    for n in g["nodes"]:
        L.append(f"cm:{n['id']} a cm:{n['type'].capitalize()} ; rdfs:label {ttl_str(n['label'])}"
                 + (" ; cm:chokepoint true" if n.get("chokepoint") else "") + " .")
    L.append("")
    for s in sources:
        L.append(f"cm:src_{s['id'].replace('-', '_')} a cm:Source ; dct:title {ttl_str(s['title'])} ; "
                 f"dct:publisher {ttl_str(s['publisher'])} ; dct:date {ttl_str(s['date'])} ; cm:url <{s['url']}> .")
    L.append("")
    # Each relationship is written twice: as a direct triple (easy to query)
    # and as a "Claim" node that can carry evidence (n-ary relation / reification).
    for e in g["edges"] + g["causal"]:
        pred = e.get("rel") or ("increases" if e["polarity"] == "+" else "decreases")
        L.append(f"cm:{e['from']} cm:{pred} cm:{e['to']} .")
        L.append(f"cm:{e['id']} a cm:Claim ; cm:subject cm:{e['from']} ; cm:predicate cm:{pred} ; cm:object cm:{e['to']}"
                 + "".join(f" ;\n    cm:supportedBy cm:src_{ev['source'].replace('-', '_')}" for ev in e["evidence"])
                 + " .")
    for l in g["loops"]:
        L.append(f"cm:loop_{l['id']} a cm:FeedbackLoop ; rdfs:label {ttl_str(l['name'])} ; cm:loopType {ttl_str(l['type'])}"
                 + "".join(f" ;\n    cm:hasLink cm:{c}" for c in l["edges"]) + " .")
    (EXPORTS / "graph.ttl").write_text("\n".join(L) + "\n", encoding="utf-8")


def cy(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"


def export_cypher(g):
    L = ["// Paste this into Neo4j Browser or Neo4j Aura (free tier). Creates the full graph.", "MATCH (n) DETACH DELETE n;"]
    for n in g["nodes"]:
        L.append(f"CREATE (:{n['type'].capitalize()} {{id:{cy(n['id'])}, label:{cy(n['label'])}, chokepoint:{str(bool(n.get('chokepoint'))).lower()}}});")
    for e in g["edges"]:
        srcs = [ev["source"] for ev in e["evidence"]]
        L.append(f"MATCH (a {{id:{cy(e['from'])}}}),(b {{id:{cy(e['to'])}}}) CREATE (a)-[:{e['rel'].upper()} {{id:{cy(e['id'])}, sources:{json.dumps(srcs)}}}]->(b);")
    for c in g["causal"]:
        srcs = [ev["source"] for ev in c["evidence"]]
        L.append(f"MATCH (a {{id:{cy(c['from'])}}}),(b {{id:{cy(c['to'])}}}) CREATE (a)-[:CAUSES {{id:{cy(c['id'])}, polarity:{cy(c['polarity'])}, sources:{json.dumps(srcs)}}}]->(b);")
    (EXPORTS / "graph.cypher").write_text("\n".join(L) + "\n", encoding="utf-8")


def export_csv(g, m):
    with open(EXPORTS / "nodes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id", "label", "type", "region", "chokepoint", "degree", "betweenness"])
        for n in g["nodes"]:
            mm = m.get(n["id"], {})
            w.writerow([n["id"], n["label"], n["type"], n.get("region", ""), n.get("chokepoint", False), mm.get("degree", ""), mm.get("betweenness", "")])
    with open(EXPORTS / "edges.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id", "from", "to", "type", "polarity", "sources"])
        for e in g["edges"]:
            w.writerow([e["id"], e["from"], e["to"], e["rel"], "", ";".join(x["source"] for x in e["evidence"])])
        for c in g["causal"]:
            w.writerow([c["id"], c["from"], c["to"], "causes", c["polarity"], ";".join(x["source"] for x in c["evidence"])])


# ---------------------------------------------------------------- visualization
def md(text):
    """Tiny, safe Markdown for config strings: **bold**, `code`, [text](url) and {repo}."""
    t = html.escape(str(text).replace("{repo}", CFG.get("repo", "")), quote=True)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', t)


def header_html():
    intro = "".join(f'<div><h3>{html.escape(h)}</h3><ul>' + "".join(f"<li>{md(x)}</li>" for x in items) + "</ul></div>"
                    for h, items in CFG.get("intro", {}).items())
    start = CFG.get("start", {}).get("note")
    return (f'<p class="meta">{md(CFG.get("meta", ""))}</p>\n  <h1>{html.escape(CFG.get("headline", CFG["title"]))}</h1>\n'
            f'  <p class="lede">{md(CFG.get("lede", ""))}</p>\n'
            + (f'  <div class="intro">{intro}</div>\n' if intro else "")
            + (f'  <p class="start">{md(start)}</p>' if start else ""))


def footer_html():
    """A quiet line at the very bottom: who made the map, if config.author is set."""
    a = CFG.get("author")
    if not a:
        return ""
    name = html.escape(a["name"])
    who = f'<a href="{html.escape(a["url"], quote=True)}" rel="author">{name}</a>' if a.get("url") else name
    repo = f' · <a href="{html.escape(CFG["repo"], quote=True)}">Source on GitHub</a>' if CFG.get("repo") else ""
    return f'<footer class="wrap foot">Made by {who}{repo}</footer>'


def build_viz(g, sources, m, manifest, prov):
    cfg = {k: v for k, v in CFG.items() if k not in ("organisations", "intro", "search_description")}
    cfg["path"] = MAP.relative_to(ROOT).as_posix() if MAP.is_relative_to(ROOT) else MAP.name
    cfg["html"] = {"sources_note": md(CFG.get("notes", {}).get("sources", "")),
                   "process_intro": md(CFG.get("process", {}).get("intro", ""))}
    payload = json.dumps({"config": cfg, "graph": g, "sources": sources, "metrics": m, "pdfs": sorted(manifest),
                          "pdf_files": {k: v["file"] for k, v in manifest.items()}, **prov},
                         ensure_ascii=False).replace("</", "<\\/")
    body = (TEMPLATE.read_text(encoding="utf-8")
            .replace("{{TITLE}}", html.escape(CFG["title"]))
            .replace("{{SEARCH}}", html.escape(CFG.get("search_description", CFG.get("lede", "")), quote=True))
            .replace("<!--{{HEADER}}-->", header_html())
            .replace("<!--{{PROCESS_INTRO}}-->", cfg["html"]["process_intro"])
            .replace("<!--{{FOOTER}}-->", footer_html())
            .replace("/*__DATA__*/null", payload))
    site = MAP / "site"
    site.mkdir(exist_ok=True)
    (site / "content.html").write_text(body, encoding="utf-8")   # body without <html>, for publishing as an artifact
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"></head><body>\n' + body + "\n</body></html>\n")
    (site / "index.html").write_text(page, encoding="utf-8")
    if CFG.get("featured"):   # the featured map is also the repository's GitHub Pages site and glossary
        (ROOT / "docs").mkdir(exist_ok=True)
        (ROOT / "docs" / "index.html").write_text(page, encoding="utf-8")


def build_map(map_dir):
    use_map(map_dir)
    print(f"\n=== {CFG['title']}  ({Path(map_dir).relative_to(ROOT) if Path(map_dir).is_relative_to(ROOT) else map_dir})")
    # 1. shape: every file against its JSON Schema (schema/*.schema.json)
    for f, name in ((MAP / "config.json", "config"), (DATA / "graph.json", "graph"), (DATA / "sources.json", "sources"),
                    (DATA / "glossary.json", "glossary"), (LIB / "sources.json", "sources"), (LIB / "glossary.json", "glossary")):
        errors.extend(S.check_file(f, name))
    # 2. meaning: ids, vocabulary, evidence and loop polarity
    g, sources = load()
    validate(g, sources)
    if errors:   # don't generate anything from a model that doesn't validate
        for e in errors: print("ERROR:", e)
        print(f"{len(errors)} error(s): nothing was generated. Fix them and build again.")
        return len(errors)
    m = metrics(g)
    manifest = check_pdfs(sources)

    # provenance: verify quotes, map citations, write database and gap report
    texts = P.load_texts(sources, warnings)
    terms = P.glossary(merged_glossary(), sources, texts, g, errors)
    if CFG.get("featured") and (MAP / "GLOSSARY.md").exists():
        (ROOT / "learn" / "00-glossary.md").write_text((MAP / "GLOSSARY.md").read_text(encoding="utf-8"), encoding="utf-8")
    status = P.verify(g, texts)
    cites, links = P.citations(sources, texts)
    stats = P.source_stats(g, sources, cites, links, set(manifest))
    for t in terms:
        for r in t["refs"]:
            stats[r["source"]]["terms"] = stats[r["source"]].get("terms", 0) + 1
    for s in sources:
        s["org"] = P.publisher_of(s)
    EXPORTS.mkdir(exist_ok=True)
    P.write_sqlite(EXPORTS / "sources.sqlite", g, sources, cites, links, stats)
    P.write_gaps(MAP / "EVIDENCE_GAPS.md", g, sources, stats, cites)
    P.write_gitignore([s for s in sources if not s.get("library")])
    if (LIB / "sources.json").exists():
        P.write_gitignore(json.loads((LIB / "sources.json").read_text(encoding="utf-8")), P.LIB_DIR)
    for kind in ("nodes", "edges", "causal", "constraints"):
        for o in g[kind]:
            for e in o.get("evidence", []):
                if e.get("status") == "not-found":
                    warnings.append(f"{o['id']}: quote not found in {e['source']}: \"{e['quote'][:60]}\"")
    orgs = {k: {"name": v[0], "kind": v[1]} for k, v in P.ORGS.items()}

    export_turtle(g, sources); export_cypher(g); export_csv(g, m)
    build_viz(g, sources, m, manifest, {"cites": cites, "links": links, "stats": stats, "orgs": orgs, "glossary": terms})

    for w in warnings: print("warning:", w)
    for e in errors: print("ERROR:", e)
    top = sorted(m.items(), key=lambda kv: -kv[1]["betweenness"])[:5]
    print(f"{len(g['nodes'])} nodes · {len(g['edges'])} relationships · {len(g['causal'])} causal links · {len(g['loops'])} loops")
    print("Loops:", ", ".join(f"{l['id']}={l['computed_type']}" for l in g["loops"]))
    print("Highest betweenness:", ", ".join(f"{k} ({v['betweenness']})" for k, v in top))
    print(f"PDFs present: {len(manifest)}/{len(sources)}  → see SOURCES_TO_DOWNLOAD.md")
    print("Evidence:", ", ".join(f"{v} {k}" for k, v in sorted(status.items())), " → see EVIDENCE_GAPS.md")
    print(f"Glossary: {len(terms)} terms, {sum(1 for t in terms if not t['refs'])} without a source → GLOSSARY.md")
    print(f"Citation network: {len(cites)} source→organisation links, {len(links)} source→source links → exports/sources.sqlite")
    return len(errors)


def main():
    maps = P.find_maps(sys.argv[1:])
    if not maps:
        sys.exit("No maps found: expected maps/<name>/config.json (or pass a map folder).")
    failed = sum(build_map(m) > 0 for m in maps)
    leaked = check_private.leaks()
    for f in leaked:
        print(f"ERROR: private source file tracked by git: {f}")
    failed += bool(leaked)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
