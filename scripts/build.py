#!/usr/bin/env python3
"""Valida el grafo, calcula métricas, revisa los PDF de las fuentes,
exporta a RDF/Turtle, Cypher y CSV, y arma la visualización.

Uso:  python3 scripts/build.py          (solo librería estándar)
"""
import csv, hashlib, json, sys
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, EXPORTS, VIZ = ROOT / "data", ROOT / "exports", ROOT / "viz"
PDF_DIR = ROOT / "sources" / "pdf"

# Relaciones por las que "fluye" algo (material, capacidad, dinero).
# Se usan para calcular el radio de impacto de quitar un nodo.
FLOW_RELS = {"supplies", "produces", "enables", "input_to", "funds"}

errors, warnings = [], []


def load():
    g = json.loads((DATA / "graph.json").read_text(encoding="utf-8"))
    s = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))
    return g, s


# ---------------------------------------------------------------- validación
def validate(g, sources):
    src_ids = {s["id"] for s in sources}
    node_ids = [n["id"] for n in g["nodes"]]
    nodes = set(node_ids)
    if len(nodes) != len(node_ids):
        errors.append("Hay ids de nodo duplicados")

    def check_ev(owner, ev, required=True):
        if required and not ev:
            errors.append(f"{owner}: sin evidencia")
        for e in ev:
            if e["source"] not in src_ids:
                errors.append(f"{owner}: fuente desconocida '{e['source']}'")
            if e.get("confidence") not in {"high", "medium", "low"}:
                errors.append(f"{owner}: confianza inválida")

    for n in g["nodes"]:
        check_ev(f"nodo {n['id']}", n.get("evidence", []), required=False)
        if n["type"] not in {"variable", "government"} and not n.get("evidence") and n["id"] != "accelerators":
            warnings.append(f"nodo {n['id']}: sin evidencia propia")
    for e in g["edges"] + g["causal"]:
        for end in (e["from"], e["to"]):
            if end not in nodes:
                errors.append(f"{e['id']}: nodo inexistente '{end}'")
        check_ev(f"relación {e['id']}", e.get("evidence", []))

    # Un ciclo es reforzador (R) si tiene un número par de enlaces negativos,
    # y de balance (B) si es impar. El validador lo comprueba.
    causal = {c["id"]: c for c in g["causal"]}
    for loop in g["loops"]:
        chain = [causal.get(i) for i in loop["edges"]]
        if None in chain:
            errors.append(f"ciclo {loop['id']}: enlace inexistente")
            continue
        for a, b in zip(chain, chain[1:] + chain[:1]):
            if a["to"] != b["from"]:
                errors.append(f"ciclo {loop['id']}: {a['id']}→{b['id']} no cierra la cadena")
        negs = sum(c["polarity"] == "-" for c in chain)
        computed = "R" if negs % 2 == 0 else "B"
        loop["computed_type"] = computed
        if computed != loop["type"]:
            errors.append(f"ciclo {loop['id']}: declarado {loop['type']} pero la polaridad da {computed} ({negs} negativos)")


# ---------------------------------------------------------------- métricas
def betweenness(nodes, adj):
    """Centralidad de intermediación (Brandes 2001), grafo no dirigido."""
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
    return {k: round(v / norm, 4) for k, v in cb.items()}  # /2 por no dirigido, *2 por normalizar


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


# ---------------------------------------------------------------- fuentes PDF
def check_pdfs(sources):
    manifest, missing = {}, []
    for s in sources:
        f = PDF_DIR / f"{s['id']}.pdf"
        if f.exists() and f.read_bytes()[:4] == b"%PDF":
            manifest[s["id"]] = {"file": f"sources/pdf/{f.name}",
                                 "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
                                 "bytes": f.stat().st_size}
        else:
            if f.exists():
                warnings.append(f"{f.name} existe pero no parece un PDF")
            missing.append(s)
    (ROOT / "sources" / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")

    how = {"direct-pdf": "Descarga directa del PDF",
           "pdf-from-landing-page": "Abrir la página y descargar el PDF que enlaza",
           "print-to-pdf": "Abrir la página e Imprimir → Guardar como PDF"}
    lines = ["# Fuentes por descargar", "",
             "Guarda cada archivo en `sources/pdf/` con el nombre exacto indicado y vuelve a correr",
             "`python3 scripts/build.py`. El script registra un hash SHA-256 de cada PDF en",
             "`sources/manifest.json`, así queda fijada la versión que respalda el mapa.", "",
             f"Faltan **{len(missing)}** de {len(sources)}.", ""]
    for s in missing:
        link = s.get("pdf_url") or s["url"]
        lines += [f"- [ ] `{s['id']}.pdf` — {s['title']} ({s['publisher']}, {s['date']})",
                  f"  - {how[s['get']]}: {link}"]
        if s.get("note"):
            lines.append(f"  - Nota: {s['note']}")
    (ROOT / "SOURCES_TO_DOWNLOAD.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return manifest


# ---------------------------------------------------------------- exportes
def ttl_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def export_turtle(g, sources):
    L = ["@prefix cm: <https://example.org/chipmap/> .",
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
    # Cada relación se escribe dos veces: como tripleta directa (fácil de consultar)
    # y como nodo "Claim" que puede llevar evidencia (relación n-aria / reificación).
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
    L = ["// Pega esto en Neo4j Browser o Neo4j Aura (gratuito). Crea el grafo completo.", "MATCH (n) DETACH DELETE n;"]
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


# ---------------------------------------------------------------- visualización
def build_viz(g, sources, m, manifest):
    payload = json.dumps({"graph": g, "sources": sources, "metrics": m, "pdfs": sorted(manifest)},
                         ensure_ascii=False).replace("</", "<\\/")
    body = (VIZ / "template.html").read_text(encoding="utf-8").replace("/*__DATA__*/null", payload)
    (VIZ / "content.html").write_text(body, encoding="utf-8")   # cuerpo sin <html>, para publicar como artefacto
    page = ('<!doctype html><html lang="es"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"></head><body>\n' + body + "\n</body></html>\n")
    (VIZ / "index.html").write_text(page, encoding="utf-8")
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(page, encoding="utf-8")  # GitHub Pages


def main():
    g, sources = load()
    validate(g, sources)
    m = metrics(g)
    manifest = check_pdfs(sources)
    EXPORTS.mkdir(exist_ok=True)
    export_turtle(g, sources); export_cypher(g); export_csv(g, m)
    build_viz(g, sources, m, manifest)

    for w in warnings: print("aviso:", w)
    for e in errors: print("ERROR:", e)
    top = sorted(m.items(), key=lambda kv: -kv[1]["betweenness"])[:5]
    print(f"\n{len(g['nodes'])} nodos · {len(g['edges'])} relaciones · {len(g['causal'])} enlaces causales · {len(g['loops'])} ciclos")
    print("Ciclos:", ", ".join(f"{l['id']}={l['computed_type']}" for l in g["loops"]))
    print("Mayor intermediación:", ", ".join(f"{k} ({v['betweenness']})" for k, v in top))
    print(f"PDF presentes: {len(manifest)}/{len(sources)}  → ver SOURCES_TO_DOWNLOAD.md")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
