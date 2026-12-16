# 4 · Building a systems map: method and technique

Guides 1–3 explain the ideas. This one is the recipe: how to build an evidence-backed systems map like this one, conceptually and technically, using this repository as the worked example. Terms in **bold** are defined in the [glossary](00-glossary.md).

The method has ten steps in three phases. In practice you loop back often; step 9 sends you back to step 4 more than once.

```
THINK                         EVIDENCE & MODEL                     BUILD & SHARE
1 Question                    5 Source registry + PDFs             8 Visualize
2 Reference mode              6 Structural layer                   9 Test against evidence, revise
3 Boundary                    7 Causal layer + loops               10 Share
4 Ontology  ───────────────── validator runs on every change ────────────────────
```

---

## Phase 1 · Think before drawing

### 1. Start from a question, not a topic

"The chip industry" is a topic; a map of it grows without end. "What limits how much AI compute China can get, and how do policies change that?" is a question, and it tells you what belongs on the map.

*In this repo:* the question came from a podcast-driven curiosity and was narrowed in the first conversation to the global supply chain, with China's capacity as the thread.

### 2. Sketch the behaviour you want to explain

Before boxes and arrows, sketch the **reference mode**: how the key variables moved over time. Shortages that come and go? Capacity that grows in steps? A gap that narrows and widens? The loops you draw later must be able to produce those shapes (Sterman 2000, ch. 3).

*In this repo:* this step was skipped, and it is the clearest improvement to make next (e.g. SMIC capacity, CoWoS capacity and Nvidia's China revenue, year by year).

### 3. Draw the boundary

List what the model explains (endogenous), what it takes as given (exogenous) and what it ignores. A **model boundary** chart is three columns on one page. Without it, every interesting fact tempts you to add a node.

*In this repo:* China's long-term industrial strategy is exogenous (it drives substitution regardless of controls); energy and data are excluded.

### 4. Design the ontology before entering data

Decide the kinds of nodes and relationships, and keep them few. Rules of thumb:

- **Separate structure from causality.** "TSMC *produces* CoWoS" (structure) and "more demand *increases* revenue" (causality) are different kinds of statement. Mixing them in one diagram is the most common mistake in systems mapping. This repo keeps them in separate lists and views.
- **Causal variables are measurable nouns** that can go up or down ("compute available to China"), never actions ("China buys chips").
- **Every relationship carries evidence.** Put this in the schema from day one; retrofitting it is painful.
- **Give everything a stable id** (`asml`, `c12`, `R2`) so text, code and queries can refer to it.

*In this repo:* [`docs/ontology.md`](../docs/ontology.md): six node types, ten structural relations, causal links with polarity, loops and constraints.

---

## Phase 2 · Evidence and model

### 5. Build the source registry, and keep the documents

Register each source once, with metadata (publisher, date, kind, URL) and an honest grade:

| Source type | Typical confidence | Watch for |
|---|---|---|
| Official data, institutional reports (CRS, CSET, SIA) | high | Can be dated |
| Specialist analysis (SemiAnalysis, think tanks) | medium | Paywalls, estimates presented as facts |
| News | medium/low | Repeats other sources; check who they cite |
| Peer-reviewed research | high on what it tests | Narrow scope; check it measures your link |
| Advocacy by an interested party | medium | Record the `perspective` |

Save every source as a PDF and pin its hash. Web pages change and links die: two of this map's original links were dead within weeks.

### 6. Write the structural layer

Who supplies, makes, funds, licenses or restricts whom. Each edge gets a claim (your paraphrase) and a **quote** (the source's exact words, under ~25 words). The quote is what makes the claim checkable: software can find it in the PDF and record the page.

```json
{"id": "e24", "from": "cxmt", "to": "ascend", "rel": "input_to",
 "evidence": [{"source": "semianalysis-ascend-ramp",
   "claim": "Domestic HBM is the binding constraint on Ascend output.",
   "quote": "We believe HBM production is the bottleneck", "confidence": "medium"}]}
```

### 7. Write the causal layer and find the loops

For each causal link, run the polarity test: "if A rises, all else equal, does B rise (+) or fall (−) compared with what it would otherwise be?" Mark **delays** where the effect takes months or years.

Then follow arrows until they close into **feedback loops**. Classify each by the sign rule: an even number of negative links makes it **reinforcing**, an odd number **balancing**. Name the **archetype** if one fits; it suggests where the **leverage** is.

Where output is capped by the scarcest input, model it as a **constraint** (`output = min(inputs)`) rather than as another loop.

*In this repo:* the validator caught a loop drafted as balancing that was actually reinforcing. Splitting it revealed two dynamics (B2 and R5) that drawing by hand had blurred.

### The validator runs on every change

Turn the ontology's rules into code (**schema validation**). Here, `scripts/build.py` fails if an id is unknown, a relationship has no evidence, a source is unregistered, or a loop's declared type contradicts its signs. It also checks every quote against its PDF. The core of the sign rule is three lines:

```python
negs = sum(link["polarity"] == "-" for link in loop_links)
computed = "R" if negs % 2 == 0 else "B"
assert computed == loop["type"]
```

---

## Phase 3 · Build and share

### 8. Visualize for questions, not for completeness

One giant diagram answers no question well. Give each question its own view (here: Structure, Causal loops, Sources), and follow Shneiderman's mantra: *overview first, zoom and filter, then details on demand*.

Technique used here:
- **Force-directed layout** (D3.js `forceSimulation`) with extra forces that carry meaning: supply-chain stage pulls nodes left to right, East/West pulls them up or down.
- **Visual encoding:** size = importance (betweenness or claims backed), colour = type, dashed = negative or restrictive, ring = chokepoint, square vs. circle = organisation vs. document.
- **Details on demand:** every click opens the evidence, with quote, page and verification status.

```js
d3.forceSimulation(nodes)
  .force("link", d3.forceLink(links).id(d => d.id).distance(70))
  .force("charge", d3.forceManyBody().strength(-320))
  .force("x", d3.forceX(d => stageColumn[d.id] * width / 6).strength(0.55));
```

### 9. Test the model against evidence, and let it change

A map is a set of hypotheses. Look actively for evidence that would *disconfirm* each loop, preferably causal studies rather than commentary, and check that agreeing sources are independent.

*In this repo:* academic papers moved R2 (substitution spiral) to *supported* and R3 (revenue erosion) to *contested*, and exposed that two HBM sources were really one (**independence of evidence**). `EVIDENCE_GAPS.md` is the standing to-do list for this step.

### 10. Share it responsibly

Generate every output from the same data (page, database, RDF, Neo4j), version the data in git, and separate what may be redistributed (public reports) from what may not (subscription articles). The quotes and hashes are always shareable even when the documents are not.

---

## Choosing tools

You do not need this repo's code to start. Match the tool to the step:

| Need | Simple start | This repo's approach |
|---|---|---|
| Sketch loops fast | Paper, Loopy (ncase.me/loopy), Kumu | — |
| Simulate stocks and flows | Vensim PLE, Stella, Insight Maker | Not yet (qualitative only) |
| Store a graph with evidence | A spreadsheet with one row per edge | JSON + validator |
| Query the graph | Spreadsheet filters | SQLite, Cypher (Neo4j), SPARQL (RDF) |
| Network metrics | Gephi, Python networkx | Brandes' algorithm in pure Python |
| Interactive web view | Kumu | D3.js single HTML file |

A good path is: paper → spreadsheet with an evidence column → this repo's structure once the map is worth sharing.

## Exercise: build a small map of your own

Pick a system you know well and spend one hour on steps 1–7:

1. Write the question in one sentence.
2. Sketch one reference-mode graph.
3. List 8–12 actors and 6–10 variables, inside a stated boundary.
4. Draw 2 loops and classify them with the sign rule.
5. Find one source for each link, with a quote.
6. Mark which link you are least sure of, and what evidence would change your mind.

Then turn it into a working map in this repository:

```bash
python3 scripts/new_map.py "My system"     # copies maps/starter/ to maps/my-system/
python3 scripts/build.py maps/my-system    # builds it; open maps/my-system/site/index.html
```

Read `maps/starter/` first: it is the thermostat from Meadows, the whole method in nine nodes and two loops. Replace its `config.json` vocabulary, then its sources and graph, rebuilding after each step so the validator catches mistakes early.

## References

- Sterman, J. D. (2000). *Business Dynamics*, ch. 3 (the modelling process) and ch. 5 (causal loop diagrams). McGraw-Hill.
- Meadows, D. H. (2008). *Thinking in Systems*. Chelsea Green.
- Shneiderman, B. (1996). The Eyes Have It: A Task by Data Type Taxonomy for Information Visualizations. *Proceedings of the IEEE Symposium on Visual Languages*.
- Bostock, M., Ogievetsky, V., & Heer, J. (2011). D3: Data-Driven Documents. *IEEE TVCG*, 17(12).
- Gruber, T. R. (1993). A translation approach to portable ontology specifications. *Knowledge Acquisition*, 5(2).
- Hogan, A., et al. (2021). Knowledge Graphs. *ACM Computing Surveys*, 54(4).
