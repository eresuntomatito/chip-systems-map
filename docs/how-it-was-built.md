# How this project was built

This document explains the technical architecture of the repository and the process followed to build it. The whole project was built in one working session on 15 December 2026, in about three hours, by **Luis Aaron Avilés** working with **Claude** (Anthropic's AI model) acting as an agent: researching, modelling, writing code, running it and checking the results, with Luis directing the scope and supplying sources.

The process is itself an example of the ideas in [`learn/03-agentic-systems.md`](../learn/03-agentic-systems.md): an agent working against an explicit schema and a validator, with a human in the loop.

---

## 1. Architecture

```mermaid
flowchart LR
    subgraph Inputs
      A[maps/&lt;map&gt;/data/sources.json<br>source registry] 
      B[maps/&lt;map&gt;/data/graph.json<br>nodes · edges · causal links<br>loops · constraints]
      C[maps/&lt;map&gt;/sources/pdf/*.pdf<br>evidence backups]
    end
    subgraph Build["scripts/build.py"]
      D[validate<br>ids · evidence · loop signs]
      E[provenance.py<br>extract text · verify quotes<br>map citations]
      F[metrics<br>degree · betweenness<br>downstream reach]
    end
    subgraph Outputs
      G[maps/&lt;map&gt;/site/index.html<br>interactive map, D3.js]
      H[exports/<br>RDF Turtle · Cypher · CSV<br>sources.sqlite]
      I[EVIDENCE_GAPS.md<br>SOURCES_TO_DOWNLOAD.md]
    end
    C --> E
    A --> D
    B --> D --> E --> F --> G
    F --> H
    E --> I
    J[maps/&lt;map&gt;/sources/inbox/] -->|scripts/ingest.py| A
```

**One engine, many maps; one source of truth, many views.** Each map lives in its own folder under `maps/`, and everything a person might edit there lives in JSON files: `config.json` for the map's vocabulary and texts, `data/graph.json` and `data/sources.json` for the model and its evidence. Everything else (the visualization, the database, the RDF and Neo4j exports, the to-do lists) is *generated* by `scripts/build.py`, so it can never drift out of sync with the data.

### Data layer

| File | Role |
|---|---|
| `config.json` | The map's vocabulary and presentation: node types and colours, relations (and which are flows), layout columns and bands, organisations to detect in citations, header texts and process steps. The engine has no topic of its own. |
| `data/graph.json` | The model: 51 nodes (companies, governments, technologies, resources, policies and causal variables), 48 structural relationships, 28 causal links with polarity, 7 feedback loops and 2 binding constraints. Every node and relationship carries `evidence`: `{source, claim, quote, confidence}`. |
| `data/sources.json` | The source registry: title, publisher, authors, date, kind (report, analysis, news, academic), URL, how to obtain the PDF, whether it may be shared, and, for interested parties, a `perspective` warning. |
| `sources/pdf/` (per map) | One PDF per source, named `<id>.pdf`. A SHA-256 hash of each is pinned in `sources/manifest.json`. |
| `sources/text/` | Text extracted from each PDF; the raw material for quote checking and citation mapping. |

The schema is documented in [`ontology.md`](ontology.md).

### Build pipeline (`scripts/build.py` + `scripts/provenance.py`)

Pure Python standard library, so it runs anywhere with Python 3.9+.

1. **Validate.** Every id referenced exists; every relationship has evidence; every evidence item points to a registered source; every loop closes, and its declared type (R/B) matches the sign rule (even number of negative links = reinforcing). The build fails on any error.
2. **Extract text** from new or changed PDFs with `pdftotext` (Poppler), falling back to `pypdf`. Scanned PDFs were handled with OCR (`tesseract`).
3. **Verify quotes.** Each quote is normalised (case, spacing, punctuation and ligatures removed) and searched for in its source text, page by page, so the page number is recorded. Status: `verified`, `not-found`, `no-quote` or `no-text`.
4. **Map citations.** Each source text is scanned for ~50 known organisations (regular expressions in `ORGS`). A mention next to attribution words ("according to", "estimates", "reported") counts as *cites*, otherwise *mentions*. URLs of other registered sources count as direct document-to-document links.
5. **Compute graph metrics.** Degree, betweenness centrality (Brandes' algorithm, implemented from scratch) and downstream reach over "flow" relationships (supplies, produces, enables, input_to, funds) for the "Simulate its removal" button.
6. **Write outputs.** The SQLite database, the RDF/Turtle, Cypher and CSV exports, the gap report, the download checklist (deleted once complete), a `.gitignore` that keeps private PDFs out of git, and the visualization.

### Visualization (`viz/template.html` → `maps/<map>/site/index.html`)

A single self-contained HTML file: the build injects the data into the template, so the page works offline, from GitHub Pages (`docs/index.html`) or as a published web page. It uses **D3.js v7** force-directed layouts, with three views:

- **Structure:** forces pull nodes into supply-chain columns (inputs on the left, users on the right) and Western vs. Chinese actors into upper and lower bands.
- **Causal loops:** variables with +/− links; selecting a loop highlights it and explains its archetype.
- **Sources:** documents (circles, coloured by kind) and the organisations they cite (squares). A publisher's square is shown only when other sources cite it.

Every panel shows the evidence with its verbatim quote, page and verification status, plus the equivalent Cypher, SPARQL or SQL query, so the page teaches the query languages as you browse.

### Tools used

| Purpose | Tool |
|---|---|
| Data and pipeline | Python 3 (standard library), JSON, SQLite |
| PDF text and OCR | Poppler `pdftotext`/`pdfinfo`, `pypdf` fallback, Tesseract OCR |
| Visualization | D3.js 7.8.5, hand-written HTML/CSS |
| Visual checks | Playwright + Chromium (screenshots at desktop and phone width) |
| RDF check | `rdflib` (parsed the Turtle export and ran SPARQL against it) |
| Version control | git (one commit per milestone) |
| Research | Web search, Wikipedia reference lists, Google Scholar (by Luis) |

### Where the work ran

Claude worked in a cloud workspace and, once Luis linked his Mac through the Claude desktop app, directly in `~/Code/chip-systems-map`. Two constraints shaped the design:

- **The cloud workspace could not download from most websites.** So Luis downloaded the PDFs (including subscription articles from the NYT, The New Yorker and Foreign Affairs, and academic papers). That split of roles turned out to be a feature: the human supplies and vouches for sources, the agent checks and models them.
- **The Mac's sandboxed shell could not delete files** until Luis granted permission, which SQLite and git need. If you run the scripts yourself in Terminal, this does not apply.

---

## 2. Process

The project went through eight stages. Each ended with a working, committed state.

### Stage 1. Framing (voice conversation)

Luis started by voice: he wanted to explore systems mapping (actors, incentives, feedback loops and bottlenecks) on the chip supply chain, AI and China's chip capacity, after listening to podcasts on the topic. Three requirements were set early:
1. Everything must be backed by public reports or publications.
2. It must be a shareable repository.
3. It must teach knowledge graphs, their link to agentic systems, and the academic foundations of systems thinking.

Decision: start with the **global supply chain** (not only China), as a small but complete prototype.

### Stage 2. Research and modelling

Targeted web searches on the SIA/BCG and CSET supply-chain reports, US export controls up to November 2026, Huawei/SMIC/HBM production estimates, CoWoS packaging, ASML and Dutch controls, Chinese mineral controls, Big Fund III and the DeepSeek efficiency debate. From these, Claude designed the **ontology** (six node types, ten structural relationship types, causal links with polarity), wrote the graph with evidence on every edge, and drafted causal loops and constraints.

**First validator catch.** The loop "Closing the gap" (B2) was drafted as balancing, but the sign rule showed it was reinforcing. Splitting it revealed two distinct dynamics: a true goal-seeking loop (B2) and an escalation loop, "Cat and mouse" (R5). Formalising the model surfaced an insight that drawing it by hand had missed.

### Stage 3. Build, visualize, translate

The pipeline, exports, learning guides and visualization were built and checked with screenshots (desktop and phone width; no console errors). The first version was in Spanish, the language of the conversation; Luis then asked for English, and the entire project (data, interface, guides, script messages) was translated.

### Stage 4. Evidence backup and verification

Luis downloaded the 30 source PDFs. Verification found:
- **28 correct, 2 wrong:** two files were saved "page not found" pages (dead links). One source was replaced (Reuters → Fortune) and one re-routed (House PDF → CSIS page).
- **Quote verification** was introduced: every claim got a short verbatim quote, checked against the PDF with its page. This caught claims attributed to the wrong source (e.g. TSMC's pricing power was not in the Futurum report; it is in Wccftech) and sharpened others (CSET's "96% US share of EDA").

### Stage 5. Provenance layer: source map and database

Luis asked for a way to see how sources cite each other. The citation network, SQLite database, Sources view and `EVIDENCE_GAPS.md` were built. The first result was substantive: two sources supporting the HBM bottleneck were **not independent** (The Substrate cites SemiAnalysis seven times), a textbook case of circular reporting.

### Stage 6. Widening the evidence

- **Subscription journalism** (NYT, The New Yorker, Foreign Affairs) added three nodes: Zeiss optics, silicon wafers, US investors in Southeast Asian data centers; an incentive link (workarounds feed supplier revenue); and an AI-server assembly chokepoint. The Foreign Affairs piece was flagged as written by an interested party (Taiwan's foreign minister).
- **Academic search.** Claude mined Wikipedia reference lists and one web search for academic sources, and proposed Google Scholar queries aimed at the gaps. Luis found and downloaded the papers. One download was the wrong article (cobalt instead of Chinese chip policy) and one was a scan, handled by OCR.

### Stage 7. Revising the model with academic evidence

The academic papers changed the model's conclusions, not just its citations:
- **R2 Substitution spiral → supported.** A quasi-experimental study (Liu et al. 2026) shows US export controls caused targeted Chinese firms to innovate more for years. Caveats added: China's drive predates the controls (Ding 2018), and more patents are not necessarily better ones (Fuller 2016).
- **R3 Revenue erosion → contested.** The first firm-level studies find no drop in US chip firms' R&D after the 2022 controls. The loop stays as a hypothesis to watch.
- **Efficiency debate (c26):** now backed by the primary study (Ho et al., NeurIPS 2024) rather than a commentary citing it.
- **New actor:** third-country governments, which research shows have agency over which superpower's data centers they host.

---

### Stage 8. Making it teachable and shareable

Luis asked that the project teach not only the content of the map but how to build maps like it, and that anyone receiving the link immediately understand what it is. Three additions followed:
- **A glossary as data** (`data/glossary.json` → `learn/00-glossary.md` and a section of the page): 36 terms on systems, causal loops, archetypes, constraints, method and knowledge graphs. Each term is cited, its sources are registered like any other evidence, quotes are verified when the PDF is available, and every term links to where it appears in the map. A term without a source is flagged.
- **A method guide** (`learn/04-building-a-systems-map.md`): ten steps from question to sharing, with this repository as the worked example.
- **An orientation header** on the page and README: what this is, what you can learn, what you can do.
- **Full-screen exploration with hover insights**: a focus mode that gives the map the whole screen, and a one-sentence `insight` on every node (a new field in the data, required by the validator) shown as a tooltip on hover: the "details on demand" principle applied one level earlier than the click.

### Stage 9. Making it reusable

Luis asked how much of the repository someone could reuse for a different topic. The honest answer was "the engine, but not without surgery": the chip map's title, colours, relation names, layout and even the list of organisations to detect were written into the code. The refactor separated the two:
- **Engine from content.** Everything topic-specific moved into `maps/chips/config.json` or onto the nodes themselves (`column`, `band`). The template, scripts and guides no longer mention chips. The config doubles as the ontology: an undefined node type or relation is now a build error.
- **A starter map and a scaffold.** `maps/starter/` is the smallest complete example, Meadows' thermostat (two balancing loops and shifting dominance, 15 verified quotes), and `scripts/new_map.py` copies it to start a new map.
- **An agent contract.** `AGENTS.md` tells an AI agent the rules of the repository: the evidence rule, the build as the gate, and never committing private sources.
- **Spreadsheets and schemas.** `scripts/sheet.py` exports a map to six CSV files and imports them back, losslessly, so people who think in spreadsheets can build maps too. JSON Schemas in `schema/` describe every file; the build checks them first, and editors use them for autocomplete.
- **A shared glossary.** The 37 core terms and the 26 sources behind them moved to `learn/`, so every map shares them; each map only notes where a term shows up in it, or adds terms of its own.
- **Checks on every push, and a citation.** A GitHub workflow builds every map, scaffolds a new one, round-trips the spreadsheet format and fails if a private source file is ever tracked (the same guard runs in the build). `CITATION.cff` says how to cite the work.
- **Proof of no regression.** The chip map was rendered before and after in a headless browser: identical text, links and node positions.

## 3. Design decisions and why

| Decision | Why |
|---|---|
| Plain JSON as the source of truth, not a graph database | Readable, diffable in git, editable by hand; graph databases are export targets (Cypher, RDF), not dependencies. |
| No edge without evidence; every claim has a verbatim quote | Makes every arrow auditable in seconds and lets software catch misattribution. |
| Confidence levels and `perspective` warnings | Sources differ in strength and interest; the map should show that, not flatten it. |
| Separate "documents" from "organisations" | Makes citation chains and non-independent evidence visible. |
| Public vs. private sources | Institutional reports are shared; copyrighted articles stay local. The map, quotes and hashes are always shareable. |
| Git exclusion as an allowlist, not a blocklist | The first rule listed private files by name, so eight newly added PDFs with unfamiliar filenames slipped into a commit. Before publishing, the rule was inverted (everything private unless marked public) and the history was rewritten to remove them. |
| Engine separate from content (`maps/<name>/config.json`) | The same code builds any map; a new topic is a new folder, not a fork of the code. Data-driven layout (`column`, `band`) replaced hand-written coordinates. |
| Standard library only, single HTML file | Anyone can clone and run it without installing a stack. |
| One commit per milestone | The git history doubles as a record of how the model evolved. |

## 4. Limits and next steps

- Citation detection is heuristic (pattern matching on organisation names), so it can over-count mentions and cannot tell *which* claim was copied.
- Polarities are qualitative; the model explains structure, not magnitudes.
- Open evidence gaps are listed in each map's `EVIDENCE_GAPS.md`, and missing PDFs in its `SOURCES_TO_DOWNLOAD.md`.
- Possible next steps: pull academic citation data from OpenAlex; import sources from Zotero; turn the extraction step into an agent that proposes new claims for human review.
