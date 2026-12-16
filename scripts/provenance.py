"""Provenance layer: source texts, quote verification, citation network,
SQLite database and evidence-gap report. Used by build.py and ingest.py.
Standard library only (text extraction uses pdftotext or pypdf if present).
"""
import json, re, shutil, sqlite3, subprocess
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF_DIR, TEXT_DIR = ROOT / "sources" / "pdf", ROOT / "sources" / "text"

# --------------------------------------------------------------- organisations
# Organisations that sources cite or mention. `pattern` is a case-insensitive
# regex; (?-i:...) marks a case-sensitive part (e.g. acronyms that are also words).
ORGS = {
    "semianalysis": ("SemiAnalysis", "analyst", r"semianalysis"),
    "epoch": ("Epoch AI", "research", r"epoch ai"),
    "usgs": ("US Geological Survey", "agency", r"(?-i:\bUSGS\b)|geological survey"),
    "bis": ("BIS (US Commerce)", "agency", r"bureau of industry and security|(?-i:\bBIS\b)"),
    "fedreg": ("Federal Register", "agency", r"federal register"),
    "uscc": ("US-China Commission (USCC)", "agency", r"(?-i:\bUSCC\b)|economic and security review commission"),
    "crs": ("Congressional Research Service", "agency", r"congressional research service|(?-i:\bCRS\b)"),
    "mofcom": ("China MOFCOM", "agency", r"(?-i:\bMOFCOM\b)|china's ministry of commerce"),
    "csis": ("CSIS", "think-tank", r"(?-i:\bCSIS\b)|center for strategic and international studies"),
    "cset": ("CSET", "think-tank", r"(?-i:\bCSET\b)|center for security and emerging technology"),
    "rand": ("RAND", "think-tank", r"(?-i:\bRAND\b)"),
    "brookings": ("Brookings", "think-tank", r"brookings"),
    "carnegie": ("Carnegie Endowment", "think-tank", r"carnegie endowment|(?-i:\bCarnegie\b)"),
    "rusi": ("RUSI", "think-tank", r"(?-i:\bRUSI\b)|royal united services"),
    "ui": ("Swedish Inst. of Int'l Affairs", "think-tank", r"swedish institute of international affairs"),
    "sia": ("Semiconductor Industry Assoc.", "industry", r"semiconductor industry association|(?-i:\bSIA\b)"),
    "bcg": ("BCG", "consultancy", r"boston consulting group|(?-i:\bBCG\b)"),
    "semi": ("SEMI", "industry", r"(?-i:\bSEMI\b)"),
    "gartner": ("Gartner", "analyst", r"gartner"),
    "trendforce": ("TrendForce", "analyst", r"trendforce"),
    "techinsights": ("TechInsights", "analyst", r"techinsights"),
    "counterpoint": ("Counterpoint", "analyst", r"counterpoint research"),
    "futurum": ("Futurum Group", "analyst", r"futurum"),
    "bloomberg": ("Bloomberg", "media", r"bloomberg"),
    "reuters": ("Reuters", "media", r"reuters"),
    "nikkei": ("Nikkei", "media", r"nikkei"),
    "ft": ("Financial Times", "media", r"financial times"),
    "wsj": ("Wall Street Journal", "media", r"wall street journal|(?-i:\bWSJ\b)"),
    "nyt": ("New York Times", "media", r"new york times|nytimes"),
    "scmp": ("South China Morning Post", "media", r"south china morning post|(?-i:\bSCMP\b)"),
    "digitimes": ("DIGITIMES", "media", r"digitimes"),
    "tomshardware": ("Tom's Hardware", "media", r"tom.s hardware"),
    "techcrunch": ("TechCrunch", "media", r"techcrunch"),
    "cnbc": ("CNBC", "media", r"(?-i:\bCNBC\b)"),
    "taipeitimes": ("Taipei Times", "media", r"taipei times"),
    "theregister": ("The Register", "media", r"the register"),
    "spglobal": ("S&P Global", "media", r"s&p global"),
    "washtimes": ("Washington Times", "media", r"washington times"),
    "fortune": ("Fortune", "media", r"(?-i:\bFortune\b)"),
    "benzinga": ("Benzinga", "media", r"benzinga"),
    "wccftech": ("Wccftech", "media", r"wccftech"),
    "comsoc": ("IEEE ComSoc", "media", r"comsoc"),
    "substrate": ("The Substrate", "media", r"the substrate"),
    "isec": ("International Security (journal)", "academic", r"international security"),
    "foreignaffairs": ("Foreign Affairs", "media", r"foreign affairs"),
    "newyorker": ("The New Yorker", "media", r"new yorker"),
    "cts": ("Center for Technology and Statecraft", "think-tank", r"center for technology and statecraft"),
    "telegeography": ("TeleGeography", "analyst", r"telegeography"),
    "sayari": ("Sayari", "analyst", r"sayari"),
    "bloomberg_econ": ("Bloomberg Economics", "analyst", r"bloomberg economics"),
}
# Which organisation published each registered source (by id prefix).
PUBLISHER = {
    "cset": "cset", "sia-bcg": "sia", "crs": "crs", "carnegie": "carnegie", "ui-": "ui", "spglobal": "spglobal",
    "toms": "tomshardware", "semianalysis": "semianalysis", "substrate": "substrate", "comsoc": "comsoc",
    "digitimes": "digitimes", "futurum": "futurum", "taipeitimes": "taipeitimes", "rusi": "rusi",
    "register": "theregister", "fortune": "fortune", "techcrunch": "techcrunch", "cnbc": "reuters",
    "washtimes": "washtimes", "rand": "rand", "brookings": "brookings", "csis": "csis", "benzinga": "benzinga",
    "wccftech": "wccftech", "farrell": "isec", "nyt": "nyt", "newyorker": "newyorker", "foreignaffairs": "foreignaffairs",
}
ATTRIB = re.compile(r"according to|estimat|report|cit(?:ed|ing|es)|data from|analys|said|says|figures|survey|research|note[sd]?\b|study|per\b", re.I)


def publisher_of(src):
    if src.get("org"):
        return src["org"]
    return next((o for p, o in PUBLISHER.items() if src["id"].startswith(p)), None)


# --------------------------------------------------------------- text
def normalize(s):
    s = s.lower().replace("ﬁ", "fi").replace("ﬂ", "fl").replace("’", "'").replace("‘", "'")
    return re.sub(r"[^0-9a-z%$€¥]+", "", s)


def extract_text(pdf, out):
    """pdftotext keeps page breaks (\\f); pypdf is the fallback."""
    if shutil.which("pdftotext"):
        subprocess.run(["pdftotext", "-layout", str(pdf), str(out)], stderr=subprocess.DEVNULL)
        return out.exists()
    try:
        import pypdf
        out.write_text("\f".join((p.extract_text() or "") for p in pypdf.PdfReader(str(pdf)).pages), encoding="utf-8")
        return True
    except Exception:
        return False


def load_texts(sources, warnings):
    TEXT_DIR.mkdir(parents=True, exist_ok=True)
    texts = {}
    for s in sources:
        pdf, txt = PDF_DIR / f"{s['id']}.pdf", TEXT_DIR / f"{s['id']}.txt"
        if pdf.exists() and (not txt.exists() or txt.stat().st_mtime < pdf.stat().st_mtime):
            if not extract_text(pdf, txt):
                warnings.append(f"could not extract text from {pdf.name}: install poppler (brew install poppler) or pip install pypdf")
        if txt.exists():
            raw = txt.read_text(encoding="utf-8", errors="ignore")
            texts[s["id"]] = {"raw": raw, "pages": [normalize(p) for p in raw.split("\f")]}
    return texts


# --------------------------------------------------------------- verification
def verify(g, texts):
    """Adds status/page to every evidence item. Status: verified, not-found,
    no-quote (claim has no quote yet) or no-text (PDF missing)."""
    counts = defaultdict(int)
    for kind in ("nodes", "edges", "causal", "constraints"):
        for o in g[kind]:
            for e in o.get("evidence", []):
                e.pop("page", None)
                t, q = texts.get(e["source"]), normalize(e.get("quote", ""))
                if not t:
                    e["status"] = "no-text"
                elif not q:
                    e["status"] = "no-quote"
                else:
                    page = next((i + 1 for i, p in enumerate(t["pages"]) if q in p), None)
                    if page:
                        e["status"], e["page"] = "verified", page
                    else:
                        e["status"] = "verified" if q in "".join(t["pages"]) else "not-found"
                counts[e["status"]] += 1
    return dict(counts)


# --------------------------------------------------------------- citation network
def citations(sources, texts):
    """Who cites whom: source → organisation (cites / mentions) and source → source (links)."""
    cites, links = [], []
    url_keys = {s["id"]: re.sub(r"^https?://(www\.)?", "", s["url"]).rstrip("/")[:60].lower() for s in sources if s.get("url")}
    for s in sources:
        t = texts.get(s["id"])
        if not t:
            continue
        flat = re.sub(r"\s+", " ", t["raw"])
        own = publisher_of(s)
        for oid, (_, _, pat) in ORGS.items():
            if oid == own:
                continue
            hits = [m for m in re.finditer(pat, flat, re.I)]
            if not hits:
                continue
            attributed = [m for m in hits if ATTRIB.search(flat[max(0, m.start() - 90): m.end() + 90])]
            ex = attributed[0] if attributed else hits[0]
            snippet = flat[max(0, ex.start() - 90): ex.end() + 90].strip()
            cites.append({"from": s["id"], "to": oid, "kind": "cites" if attributed else "mentions",
                          "count": len(hits), "example": "…" + snippet + "…"})
        low = flat.lower()
        for other, key in url_keys.items():
            if other != s["id"] and len(key) > 15 and key in low:
                links.append({"from": s["id"], "to": other})
    return cites, links


def source_stats(g, sources, cites, links, pdfs):
    stats = {s["id"]: {"claims": 0, "verified": 0, "targets": set(), "cites": 0, "cited_by": set(), "pdf": s["id"] in pdfs} for s in sources}
    for kind in ("nodes", "edges", "causal", "constraints"):
        for o in g[kind]:
            for e in o.get("evidence", []):
                st = stats.get(e["source"])
                if st:
                    st["claims"] += 1; st["targets"].add(o["id"]); st["verified"] += e.get("status") == "verified"
    pub = defaultdict(list)
    for s in sources:
        pub[publisher_of(s)].append(s["id"])
    for c in cites:
        stats[c["from"]]["cites"] += 1
        for sid in pub.get(c["to"], []):
            stats[sid]["cited_by"].add(c["from"])
    for l in links:
        stats[l["to"]]["cited_by"].add(l["from"])
    return {k: {**v, "targets": sorted(v["targets"]), "cited_by": sorted(v["cited_by"])} for k, v in stats.items()}


# --------------------------------------------------------------- SQLite
def write_sqlite(path, g, sources, cites, links, stats):
    path.unlink(missing_ok=True)
    db = sqlite3.connect(path)
    db.executescript("""
    CREATE TABLE sources(id TEXT PRIMARY KEY, title TEXT, publisher TEXT, org TEXT, authors TEXT, date TEXT,
        kind TEXT, share TEXT, url TEXT, has_pdf INT, claims INT, verified INT);
    CREATE TABLE orgs(id TEXT PRIMARY KEY, name TEXT, kind TEXT);
    CREATE TABLE nodes(id TEXT PRIMARY KEY, label TEXT, type TEXT, region TEXT, chokepoint INT);
    CREATE TABLE relations(id TEXT PRIMARY KEY, src TEXT, dst TEXT, kind TEXT, rel TEXT, polarity TEXT);
    CREATE TABLE evidence(target TEXT, target_kind TEXT, source_id TEXT REFERENCES sources(id), claim TEXT,
        quote TEXT, page INT, confidence TEXT, status TEXT);
    CREATE TABLE citations(source_id TEXT REFERENCES sources(id), org_id TEXT REFERENCES orgs(id), kind TEXT, n INT, example TEXT);
    CREATE TABLE links(source_id TEXT, cited_source_id TEXT);
    """)
    db.executemany("INSERT INTO sources VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                   [(s["id"], s["title"], s["publisher"], publisher_of(s), s.get("authors"), s["date"], s["kind"], s.get("share"),
                     s["url"], int(stats[s["id"]]["pdf"]), stats[s["id"]]["claims"], stats[s["id"]]["verified"]) for s in sources])
    db.executemany("INSERT INTO orgs VALUES (?,?,?)", [(k, v[0], v[1]) for k, v in ORGS.items()])
    db.executemany("INSERT INTO nodes VALUES (?,?,?,?,?)", [(n["id"], n["label"], n["type"], n.get("region"), int(bool(n.get("chokepoint")))) for n in g["nodes"]])
    db.executemany("INSERT INTO relations VALUES (?,?,?,?,?,?)",
                   [(e["id"], e["from"], e["to"], "structural", e["rel"], None) for e in g["edges"]] +
                   [(c["id"], c["from"], c["to"], "causal", "causes", c["polarity"]) for c in g["causal"]])
    rows = []
    for kind in ("nodes", "edges", "causal", "constraints"):
        for o in g[kind]:
            for e in o.get("evidence", []):
                rows.append((o["id"], kind, e["source"], e["claim"], e.get("quote"), e.get("page"), e["confidence"], e.get("status")))
    db.executemany("INSERT INTO evidence VALUES (?,?,?,?,?,?,?,?)", rows)
    db.executemany("INSERT INTO citations VALUES (?,?,?,?,?)", [(c["from"], c["to"], c["kind"], c["count"], c["example"]) for c in cites])
    db.executemany("INSERT INTO links VALUES (?,?)", [(l["from"], l["to"]) for l in links])
    db.commit(); db.close()


# --------------------------------------------------------------- reports
def write_gaps(path, g, sources, stats, cites):
    src = {s["id"]: s for s in sources}
    cited = {(c["from"], c["to"]) for c in cites if c["kind"] == "cites"}
    label = {n["id"]: n["label"] for n in g["nodes"]}
    name = lambda o: o.get("label") or o.get("name") or f"{label.get(o.get('from'), o.get('from'))} → {label.get(o.get('to'), o.get('to'))}"
    unverified, weak, news_only, dependent = [], [], [], []
    for kind in ("nodes", "edges", "causal", "constraints"):
        for o in g[kind]:
            ev = o.get("evidence", [])
            for e in ev:
                if e.get("status") != "verified":
                    unverified.append(f"- `{o['id']}` {name(o)} — *{e['claim']}* ({e['source']}: {e.get('status')})")
            ids = sorted({e["source"] for e in ev})
            for a in ids:
                for b in ids:
                    if a != b and (a, publisher_of(src[b])) in cited:
                        dependent.append(f"- `{o['id']}` {name(o)} — `{a}` cites {publisher_of(src[b])}, which published `{b}`: check that it is not just repeating it")
            if ev and kind in ("edges", "causal", "constraints"):
                if all(e["confidence"] == "low" for e in ev):
                    weak.append(f"- `{o['id']}` {name(o)} — only low-confidence evidence")
                if all(src.get(e["source"], {}).get("kind") == "news" for e in ev):
                    news_only.append(f"- `{o['id']}` {name(o)} — supported only by news ({', '.join(sorted({e['source'] for e in ev}))})")
    unused = [f"- `{k}`" for k, v in stats.items() if v["claims"] == 0 and not v.get("terms")]
    L = ["# Evidence gaps", "",
         "Generated by `scripts/build.py`. Use this list to decide which academic papers, reports or",
         "articles (e.g. NYT, FT) are worth adding: each gap is a claim the map leans on with thin support.", "",
         f"## Claims not yet verified against a PDF ({len(unverified)})", "", *unverified, "",
         f"## Relationships backed only by low-confidence evidence ({len(weak)})", "", *weak, "",
         f"## Relationships backed only by news articles ({len(news_only)})", "", *news_only, "",
         f"## Claims whose sources may not be independent ({len(dependent)})", "",
         "Two sources that agree only count as corroboration if one is not simply repeating the other.",
         "This check works at the organisation level, so read each case: citing a publisher elsewhere",
         "in the text does not prove the claim was copied.", "", *dependent, "",
         f"## Registered sources not used by any claim ({len(unused)})", "", *unused, ""]
    path.write_text("\n".join(L), encoding="utf-8")


def write_gitignore(sources):
    """Allowlist, not blocklist: every PDF and text is private unless its source is
    marked "share": "public". A new file, whatever its name, can never leak into git."""
    lines = ["# Generated by scripts/build.py. Everything here stays local unless listed below.",
             "inbox/", "rejected/", "pdf/*", "text/*", "!pdf/.gitkeep"]
    for s in sources:
        if s.get("share") == "public":
            lines += [f"!pdf/{s['id']}.pdf", f"!text/{s['id']}.txt"]
    (ROOT / "sources" / ".gitignore").write_text("\n".join(lines) + "\n", encoding="utf-8")


# --------------------------------------------------------------- glossary
def glossary(terms, sources, texts, g, errors):
    """Validates the glossary, verifies any quotes, and writes learn/00-glossary.md.
    Returns the terms with `kinds` (where each map link points) and quote status."""
    src = {s["id"]: s for s in sources}
    kinds = {}
    for k in ("nodes", "edges", "causal", "loops", "constraints"):
        for o in g[k]:
            kinds[o["id"]] = k
    for t in terms:
        for m in t.get("map", []):
            if m not in kinds:
                errors.append(f"glossary '{t['term']}': unknown map id '{m}'")
        t["kinds"] = {m: kinds.get(m) for m in t.get("map", [])}
        for r in t["refs"]:
            if r["source"] not in src:
                errors.append(f"glossary '{t['term']}': unknown source '{r['source']}'")
            q, tx = normalize(r.get("quote", "")), texts.get(r["source"])
            if q and tx:
                page = next((i + 1 for i, p in enumerate(tx["pages"]) if q in p), None)
                r["status"] = "verified" if page or q in "".join(tx["pages"]) else "not-found"
                if page:
                    r["pdf_page"] = page
            elif q:
                r["status"] = "no-text"

    def cite(sid):
        s = src[sid]
        authors = s["authors"].split(",")[0].strip().split(" (")[0]
        etal = " et al." if "," in s["authors"] else ""
        return f"{authors.split(' ')[-1]}{etal} ({s['date'][:4]})"

    L = ["# Glossary", "",
         "Key terms for reading this map and for building maps like it. Each definition is written in plain",
         "words and cites where the concept comes from; *In this map* points to where you can see it.",
         "Generated from `data/glossary.json` by `scripts/build.py`; edit the JSON, not this file.", ""]
    groups = []
    for t in terms:
        if t["group"] not in groups:
            groups.append(t["group"])
    L += ["Sections: " + " · ".join(f"[{gname}](#{re.sub(r'[^a-z0-9 -]', '', gname.lower()).replace(' ', '-')})" for gname in groups), ""]
    for gname in groups:
        L += [f"## {gname}", ""]
        for t in [t for t in terms if t["group"] == gname]:
            refs = "; ".join(cite(r["source"]) + (f", {r['locator']}" if r.get("locator") else "") +
                             (f" — “{r['quote']}” ✓" if r.get("status") == "verified" else "") for r in t["refs"])
            L += [f"**{t['term']}**", "", t["definition"], "",
                  f"*In this map:* {t['in_map']}" + (f" (`{'`, `'.join(t['map'])}`)" if t.get("map") else ""), "",
                  f"*Source:* {refs}" if refs else "*Source:* none yet. This term needs a citation (see `EVIDENCE_GAPS.md`).", ""]
    used = sorted({r["source"] for t in terms for r in t["refs"]}, key=lambda s: src[s]["authors"])
    L += ["## References", ""]
    for sid in used:
        s = src[sid]
        L.append(f"- {s['authors']} ({s['date'][:4]}). *{s['title']}*. {s['publisher']}. {s['url']}")
    (ROOT / "learn" / "00-glossary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return terms
