# Global chip & AI supply chain: a systems map

A systems map of the semiconductor ecosystem behind AI (actors, bottlenecks, policies and feedback loops) built as an **evidence-backed knowledge graph**. Every node and arrow is backed by a public source, with its PDF kept in the repository.

It is also a learning project on three fronts:

| Guide | Topic |
|---|---|
| [`learn/01-systems-thinking.md`](learn/01-systems-thinking.md) | Causal loops, R/B, delays, archetypes, theory of constraints, leverage points |
| [`learn/02-knowledge-graphs.md`](learn/02-knowledge-graphs.md) | RDF vs. property graphs, ontology, provenance, centrality, Cypher and SPARQL |
| [`learn/03-agentic-systems.md`](learn/03-agentic-systems.md) | KG + LLM, GraphRAG, the graph as an agent's memory and contract |
| [`docs/how-it-was-built.md`](docs/how-it-was-built.md) | The architecture, tools and seven-stage process behind this repository, built by a human and an AI agent working together |

## What's inside

```
data/graph.json        nodes, relationships, causal links, loops and constraints
data/sources.json      source registry with URLs, publisher, kind and share (public/private)
sources/pdf/           PDF backup of every source  →  see SOURCES_TO_DOWNLOAD.md
sources/text/          text extracted from each PDF (used to verify quotes and map citations)
sources/inbox/         drop new PDFs here, then run scripts/ingest.py
scripts/build.py       validates, verifies quotes, maps citations, exports, builds the visualization
scripts/provenance.py  the provenance layer: quote verification, citation network, SQLite, gap report
scripts/ingest.py      registers new PDFs as sources
scripts/queries.sql    example SQL over the source database
EVIDENCE_GAPS.md       generated list of weak, unverified or non-independent evidence
viz/index.html         interactive visualization (D3.js), a single file
exports/               the graph as Turtle (RDF), Cypher (Neo4j) and CSV, plus sources.sqlite
docs/ontology.md       node types, relations and validator rules
docs/how-it-was-built.md  architecture, tools and the process followed
```

## Usage

```bash
python3 scripts/build.py      # Python 3.9+ standard library only
open viz/index.html           # or publish docs/ with GitHub Pages
```

The build verifies that every claim's quote appears in its source PDF and records the page, extracts which organisations each source cites, writes `exports/sources.sqlite`, and regenerates `EVIDENCE_GAPS.md`. It stops with an error if an edge has no evidence, if a source is not registered, or if a loop declared as reinforcing (R) actually has balancing (B) polarity.

## Views

- **Structure:** who supplies, makes, funds or restricts whom. Node size shows betweenness and a pink ring marks a bottleneck. "Simulate its removal" shows which nodes lose supply downstream.
- **Causal loops:** seven loops (R1 AI demand flywheel, B1 packaging bottleneck, R2 substitution spiral, R3 incumbent revenue erosion, B2 closing the gap, R5 cat and mouse, R4 chips vs. minerals).
- **Constraints:** K1, Ascend output limited by HBM, and K2, Western accelerators limited by CoWoS.
- **Sources:** a citation map of the documents behind the model and the organisations they cite (SemiAnalysis, Bloomberg, USGS…), plus a sortable source database. Open a source to see the claims it backs, with quote, page and verification status, and whom it cites.

Every selection shows its evidence and the equivalent Cypher, SPARQL or SQL query.

## Adding your own sources

1. Save the PDF in `sources/inbox/` (any file name). Subscription articles (NYT, New Yorker, FT) and academic papers are welcome.
2. Run `python3 scripts/ingest.py`: it gives the PDF an id, extracts its text and adds a stub to `data/sources.json`.
3. Fill in the stub (title, publisher, date, URL, kind) and add claims in `data/graph.json` with a short **verbatim quote**.
4. Run `python3 scripts/build.py`: the quote is checked against the PDF and the page recorded.

`EVIDENCE_GAPS.md` tells you where new sources would help most: claims with only low-confidence or news support, and claims whose sources may be repeating each other.

Text extraction uses `pdftotext` (`brew install poppler`) or, as a fallback, `pip install pypdf`.

## Source backups

Each source is saved as `sources/pdf/<id>.pdf`. The build records its SHA-256 hash in `sources/manifest.json`, pinning the exact version that backs the map even if the original page changes. The list of missing PDFs is regenerated in `SOURCES_TO_DOWNLOAD.md`.

> Sharing: each source has `"share": "public"` or `"private"`. The build writes `sources/.gitignore` so the PDFs and full texts of private sources (news articles, subscription content, journal papers) never reach git; only public reports (CRS, CSET, SIA/BCG, UI) are committed. The map itself, quotes and hashes are always shareable.

## Confidence and limits

- **High:** institutional report or official data. **Medium:** specialist analysis. **Low:** estimate or industry rumour.
- Estimates of Chinese production (Ascend, CXMT HBM) vary widely between sources: from ~2 to ~7 million HBM stacks for 2026.
- Polarities are qualitative: the map explains structure; it does not predict magnitudes.
- Data as of 15 December 2026.

## License

Data and text under CC BY 4.0; code under MIT. Cited sources belong to their authors.
