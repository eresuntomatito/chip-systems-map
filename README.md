# Global chip & AI supply chain: a systems map

A systems map of the semiconductor ecosystem behind AI (actors, bottlenecks, policies and feedback loops) built as an **evidence-backed knowledge graph**. Every node and arrow is backed by a public source, with its PDF kept in the repository.

It is also a learning project on three fronts:

| Guide | Topic |
|---|---|
| [`learn/01-systems-thinking.md`](learn/01-systems-thinking.md) | Causal loops, R/B, delays, archetypes, theory of constraints, leverage points |
| [`learn/02-knowledge-graphs.md`](learn/02-knowledge-graphs.md) | RDF vs. property graphs, ontology, provenance, centrality, Cypher and SPARQL |
| [`learn/03-agentic-systems.md`](learn/03-agentic-systems.md) | KG + LLM, GraphRAG, the graph as an agent's memory and contract |

## What's inside

```
data/graph.json        nodes, relationships, causal links, loops and constraints
data/sources.json      source registry (30) with URLs and how to get each PDF
sources/pdf/           PDF backup of every source  →  see SOURCES_TO_DOWNLOAD.md
scripts/build.py       validates, computes metrics, exports and builds the visualization
viz/index.html         interactive visualization (D3.js), a single file
exports/               the same graph as Turtle (RDF), Cypher (Neo4j) and CSV
docs/ontology.md       node types, relations and validator rules
```

## Usage

```bash
python3 scripts/build.py      # Python 3.9+ standard library only
open viz/index.html           # or publish docs/ with GitHub Pages
```

The build stops with an error if an edge has no evidence, if a source is not registered, or if a loop declared as reinforcing (R) actually has balancing (B) polarity.

## Views

- **Structure:** who supplies, makes, funds or restricts whom. Node size shows betweenness and a pink ring marks a bottleneck. "Simulate its removal" shows which nodes lose supply downstream.
- **Causal loops:** seven loops (R1 AI demand flywheel, B1 packaging bottleneck, R2 substitution spiral, R3 incumbent revenue erosion, B2 closing the gap, R5 cat and mouse, R4 chips vs. minerals).
- **Constraints:** K1, Ascend output limited by HBM, and K2, Western accelerators limited by CoWoS.

Every selection shows its evidence and the equivalent Cypher and SPARQL query.

## Source backups

Each source is saved as `sources/pdf/<id>.pdf`. The build records its SHA-256 hash in `sources/manifest.json`, pinning the exact version that backs the map even if the original page changes. The list of missing PDFs is regenerated in `SOURCES_TO_DOWNLOAD.md`.

> A note on sharing: PDFs of institutional reports (CSET, SIA, CRS, UI) can usually be redistributed; news articles saved with "Print → PDF" are for personal use. If the repo is public, consider keeping `sources/pdf/` out of git (commented out in `.gitignore`) and committing only `manifest.json` with the hashes.

## Confidence and limits

- **High:** institutional report or official data. **Medium:** specialist analysis. **Low:** estimate or industry rumour.
- Estimates of Chinese production (Ascend, CXMT HBM) vary widely between sources: from ~2 to ~7 million HBM stacks for 2026.
- Polarities are qualitative: the map explains structure; it does not predict magnitudes.
- Data as of 15 December 2026.

## License

Data and text under CC BY 4.0; code under MIT. Cited sources belong to their authors.
