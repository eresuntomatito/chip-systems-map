# Global chip & AI supply chain: a systems map

**[Open the interactive map →](https://eresuntomatito.github.io/chip-systems-map/)** · no install, works on phone and desktop

**What this is.** Two things in one repository: a reusable **engine** for building evidence-backed systems maps, and its featured map, an interactive, evidence-backed map of the global chip supply chain behind artificial intelligence: who makes what, who depends on whom, where the chokepoints are, and the feedback loops driving the US–China contest. Every arrow is backed by a public source, with the exact quote and page, checked automatically against the PDF.

**What you can learn**
- Where the real bottlenecks are (EUV lithography, HBM memory, CoWoS packaging, AI servers, critical minerals) and who controls them.
- How export controls ripple through the system, including effects nobody intended.
- How to read *and build* a systems map: feedback loops, archetypes, knowledge graphs, evidence and provenance.

**What you can do with it**
- **Explore** the map: [open it online](https://eresuntomatito.github.io/chip-systems-map/), or open `maps/chips/site/index.html` locally, and switch between Structure, Causal loops and Sources.
- **Check** any claim: every node and arrow shows its source, quote, page and verification status.
- **Query** it: SQL (`maps/chips/exports/sources.sqlite`), Cypher for Neo4j, SPARQL for RDF.
- **Extend** it: drop a PDF in `maps/chips/sources/inbox/`, run two scripts, and the new evidence is verified and mapped.
- **Build your own map** on any topic: `python3 scripts/new_map.py "Your topic"` (see [Make your own map](#make-your-own-map)).
- **Learn** how: follow the guides below.

## Learning path

| Read | What it gives you |
|---|---|
| [`learn/00-glossary.md`](learn/00-glossary.md) | 37 key terms (systems, causal loops, archetypes, constraints, method, knowledge graphs), each cited and linked to the map |
| [`learn/01-systems-thinking.md`](learn/01-systems-thinking.md) | Causal loops, R/B, delays, archetypes, theory of constraints, leverage points |
| [`learn/02-knowledge-graphs.md`](learn/02-knowledge-graphs.md) | RDF vs. property graphs, ontology, provenance, centrality, Cypher, SPARQL and SQL |
| [`learn/03-agentic-systems.md`](learn/03-agentic-systems.md) | KG + LLM, GraphRAG, the graph as an agent's memory and contract |
| [`learn/04-building-a-systems-map.md`](learn/04-building-a-systems-map.md) | The method, step by step, with this repo as the worked example, plus tools and an exercise |
| [`docs/how-it-was-built.md`](docs/how-it-was-built.md) | The architecture, tools and process behind this repository, built by a human and an AI agent together |

## What's inside

The repository separates the **engine** (code, template, guides), which is the same for every map, from the **maps** (content), one folder each.

```
scripts/build.py         validates, verifies quotes, maps citations, exports, renders each map's page
scripts/provenance.py    the provenance layer: quote verification, citation network, SQLite, gap report
scripts/ingest.py        registers new PDFs as sources of a map
scripts/new_map.py       creates a new map folder from the starter map
scripts/sheet.py         exports a map to CSV files for a spreadsheet, and imports them back
scripts/check_private.py fails if git holds a private source file (build, CI and pre-commit hook)
schema/                  JSON Schemas for every data file (checked by the build; editors use them too)
scripts/queries.sql      example SQL over a map's source database
viz/template.html        the page engine (D3.js): Structure, Causal loops and Sources views
learn/                   guides: glossary, systems thinking, knowledge graphs, agents, method
learn/glossary.json      the shared core glossary (definitions with sources), used by every map
learn/sources.json       the shared library: sources behind the core glossary
docs/                    ontology, how it was built, and the published page (GitHub Pages)
AGENTS.md                the contract for AI agents working in this repo
CITATION.cff             how to cite this repository (GitHub shows a "Cite this repository" button)
.github/workflows/       the automatic check that runs on every push

maps/<name>/             one map: everything specific to a topic lives here
  config.json            title, texts, node types, relations, layout, organisations to detect
  data/graph.json        nodes, relationships, causal links, loops and constraints
  data/sources.json      source registry with URLs, publisher, kind and share (public/private)
  data/glossary.json     where core glossary terms show up in this map, plus terms of its own
  sources/pdf/           PDF backup of every source (private ones stay on your computer)
  sources/text/          text extracted from each PDF (used to verify quotes and map citations)
  sources/inbox/         drop new PDFs here, then run scripts/ingest.py
  site/index.html        the generated interactive page, a single file
  exports/               the graph as Turtle (RDF), Cypher (Neo4j) and CSV, plus sources.sqlite
  EVIDENCE_GAPS.md       generated list of weak, unverified or non-independent evidence

maps/chips/              the featured map: the global chip and AI supply chain
maps/starter/            the smallest complete example: Meadows' thermostat, to copy
```

## Usage

```bash
python3 scripts/build.py              # builds every map; Python 3.9+ standard library only
python3 scripts/build.py maps/chips   # builds one map
open maps/chips/site/index.html
```

The build verifies that every claim's quote appears in its source PDF and records the page, extracts which organisations each source cites, writes `exports/sources.sqlite`, and regenerates `EVIDENCE_GAPS.md`. It stops with an error if an edge has no evidence, if a source is not registered, if a node type or relation is not defined in the map's `config.json`, or if a loop declared as reinforcing (R) actually has balancing (B) polarity. The featured map (`"featured": true`) is also written to `docs/index.html` for GitHub Pages and its glossary to `learn/00-glossary.md`.

## Make your own map

1. **Start from a copy.** Click **Use this template** on GitHub (or fork or clone), then run `python3 scripts/new_map.py "Your topic"`. It copies the starter map to `maps/your-topic/`, which builds straight away.
2. **Define your vocabulary** in `config.json`: the node types (with colours), the relations (and which ones are flows), the layout columns and bands, and the header texts. This is your ontology: the build rejects anything not defined here.
3. **Register sources** in `data/sources.json` (sources already in the shared library, `learn/sources.json`, can be cited directly), and put their PDFs in `sources/pdf/` (or in `sources/inbox/` and run `scripts/ingest.py maps/your-topic`).
4. **Model** in `data/graph.json`: nodes with a `column` and `band`, relationships, causal links with a polarity, and loops. Every relationship needs evidence: a source id and a short verbatim quote.
5. **Build and fix** with `python3 scripts/build.py maps/your-topic`, then read `EVIDENCE_GAPS.md`.

**Prefer a spreadsheet?** `python3 scripts/sheet.py export maps/your-topic` writes the map as six CSV files (sources, nodes, relationships, causal links, loops, evidence) that open as tabs in Excel or Google Sheets. Edit them, then `python3 scripts/sheet.py import maps/your-topic` and build. **Prefer an editor?** VS Code picks up the JSON Schemas in `schema/` automatically: autocomplete and errors as you type.

**Checks on GitHub.** Every push runs `.github/workflows/check.yml`: no private source files, every map builds, a new map can be scaffolded, and the spreadsheet round trip is lossless. A red cross on a commit means one of those failed. To catch a private file before it is even committed, install the hook: `ln -s ../../scripts/check_private.py .git/hooks/pre-commit`.

The [method guide](learn/04-building-a-systems-map.md) explains each step, and [`docs/ontology.md`](docs/ontology.md) every field. Working with an AI agent? Point it at [`AGENTS.md`](AGENTS.md).

## Views

- **Structure:** who supplies, makes, funds or restricts whom. Node size shows betweenness and a pink ring marks a bottleneck. "Simulate its removal" shows which nodes lose supply downstream.
- **Causal loops:** seven loops (R1 AI demand flywheel, B1 packaging bottleneck, R2 substitution spiral, R3 incumbent revenue erosion, B2 closing the gap, R5 cat and mouse, R4 chips vs. minerals).
- **Constraints:** K1, Ascend output limited by HBM, and K2, Western accelerators limited by CoWoS.
- **Sources:** a citation map of the documents behind the model and the organisations they cite (SemiAnalysis, Bloomberg, USGS…), plus a sortable source database. Open a source to see the claims it backs, with quote, page and verification status, and whom it cites.

Every selection shows its evidence and the equivalent Cypher, SPARQL or SQL query.

## Adding your own sources

1. Save the PDF in `maps/<map>/sources/inbox/` (any file name). Subscription articles (NYT, New Yorker, FT) and academic papers are welcome.
2. Run `python3 scripts/ingest.py maps/<map>`: it gives the PDF an id, extracts its text and adds a stub to the map's `data/sources.json`.
3. Fill in the stub (title, publisher, date, URL, kind) and add claims in `data/graph.json` with a short **verbatim quote**.
4. Run `python3 scripts/build.py maps/<map>`: the quote is checked against the PDF and the page recorded.

`EVIDENCE_GAPS.md` tells you where new sources would help most: claims with only low-confidence or news support, and claims whose sources may be repeating each other.

Text extraction uses `pdftotext` (`brew install poppler`) or, as a fallback, `pip install pypdf`.

## Source backups

Each source is saved as `maps/<map>/sources/pdf/<id>.pdf`. The build records its SHA-256 hash in the map's `sources/manifest.json`, pinning the exact version that backs the map even if the original page changes. The list of missing PDFs is regenerated in `SOURCES_TO_DOWNLOAD.md`.

> Sharing: each source has `"share": "public"` or `"private"`. The build writes each map's `sources/.gitignore` so the PDFs and full texts of private sources (news articles, subscription content, journal papers) never reach git; only public reports (CRS, CSET, SIA/BCG, UI) are committed. The map itself, quotes and hashes are always shareable.

## Confidence and limits

- **High:** institutional report or official data. **Medium:** specialist analysis. **Low:** estimate or industry rumour.
- Estimates of Chinese production (Ascend, CXMT HBM) vary widely between sources: from ~2 to ~7 million HBM stacks for 2026.
- Polarities are qualitative: the map explains structure; it does not predict magnitudes.
- Data as of 15 December 2026.

## Author

Made by [Luis Aarón Avilés](https://www.linkedin.com/in/luisaaronaviles/), working with Claude as an AI agent.

## License

Data and text under CC BY 4.0; code under MIT. Cited sources belong to their authors.
