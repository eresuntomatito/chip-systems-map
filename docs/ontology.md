# Ontology and data format

Each map lives in `maps/<name>/`. Every file has a JSON Schema in `schema/`, which the build checks first (shape), before its own rules (meaning). Its vocabulary is in `config.json`, its model in `data/graph.json`, its sources in `data/sources.json`. Everything is validated with `python3 scripts/build.py maps/<name>`.

The node types and relations below are the **chip map's** ontology. Another map defines its own in its `config.json` (see [Map configuration](#map-configuration-configjson)); the build rejects any type or relation the config does not define.

## Nodes

```json
{"id": "cowos", "label": "Advanced packaging (CoWoS)", "type": "technology",
 "column": 4, "band": "upper", "region": "TW", "desc": "…", "insight": "One sentence: the key takeaway, shown on hover.", "chokepoint": true,
 "evidence": [{"source": "<id from sources.json>", "claim": "…", "quote": "verbatim words from the source", "confidence": "high|medium|low"}]}
```

`desc` says what the node *is*; `insight` says why it *matters*, in one sentence drawn from its evidence (the build warns if it is missing).
`claim` is our paraphrase; `quote` is a short verbatim passage from the source (under ~25 words). The build
checks the quote against the PDF text, ignoring spacing, punctuation and case, and adds `status`
(`verified`, `not-found`, `no-quote`, `no-text`) and `page` in the generated outputs.

| type | What it represents | Examples |
|---|---|---|
| `company` | A company or group of companies | ASML, TSMC, Huawei |
| `government` | A government or agency | Commerce/BIS, Dutch government |
| `technology` | A technical capability or intermediate product | EUV, HBM, CoWoS |
| `resource` | A natural resource or material | Gallium, germanium |
| `policy` | A law, rule or programme | Export controls, Big Fund III |
| `variable` | A quantity that rises or falls (causal view only) | Compute available to China |

`chokepoint: true` = few suppliers, hard to substitute, and needed downstream.

`column` and `band` place the node in the Structure view: `column` is its position from left to right (0 to `layout.columns − 1`, here inputs on the left and users on the right) and `band` its vertical lane, one of the names in `layout.bands`. In the chip map the bands are `top` (US and allied policy), `upper` (Western actors), `middle` (no region), `lower` (Chinese actors) and `bottom` (Chinese policy). Causal variables need neither.

`evidence_optional: true` silences the "no evidence of its own" warning for a node whose evidence sits on its relationships (an umbrella node such as `accelerators`).

## Structural relations (`edges`)

Each relation is defined in `config.json` under `relations`, with a `label`, `flow: true` if material, capacity or money flows along it (used for "downstream" reach and the removal simulation), and an optional `style`: `restrict` (pink dashed), `fund` (dotted) or plain.

| rel | Reading | Counts as flow |
|---|---|---|
| `supplies` | A supplies B | yes |
| `produces` | A produces B | yes |
| `enables` | A is a technical precondition for B | yes |
| `input_to` | A is an input to B | yes |
| `funds` | A funds B | yes |
| `designs_for` | A designs, B fabricates | no |
| `restricts` | A restricts B | no |
| `enacts` | A enacts policy B | no |
| `licenses` | A licenses B | no |
| `pressures` | A pressures B | no |

## Causal links (`causal`)

```json
{"id": "c12", "from": "v_control_strength", "to": "v_cn_substitution", "polarity": "+",
 "delay": false, "contested": false, "evidence": [ … ]}
```

- `delay`: the effect takes time to arrive (months or years).
- `contested`: there is evidence both ways. The evidence must include both positions.

## Loops (`loops`) and constraints (`constraints`)

A loop is an ordered list of causal ids that must close (each link's `to` is the next link's `from`). Its `type` (R/B) must match the sign rule. A constraint names its `binding` resource and the nodes involved.

## Sources (`data/sources.json`)

| field | meaning |
|---|---|
| `id` | `publisher-year-topic`; the PDF is `sources/pdf/<id>.pdf` |
| `kind` | `report`, `analysis`, `news` or `academic` |
| `share` | `public` (redistributable, committed to git) or `private` (kept local) |
| `get` | how to obtain it: `direct-pdf`, `pdf-from-landing-page`, `print-to-pdf`, `user-provided` |
| `org` | the publisher's organisation id, matching a key in `config.json` `organisations` (draws the "published by" line in the Sources view) |

## Glossary (`learn/glossary.json` and `data/glossary.json`)

The **core glossary** in `learn/glossary.json` is shared by every map: each term has a `group`, a `definition` and `refs` (`{source, locator, quote}`), with its sources registered in the shared library `learn/sources.json` (their PDFs and texts go in `learn/sources/`). A map's own `data/glossary.json` holds:

- **notes on core terms**: `{"term": "Loop dominance", "in_map": "where it shows up here", "map": ["B2"]}` (no definition), and
- **terms of its own**: entries with a `definition`, `group` and `refs`, cited from the map's sources.

The build merges them into the map's `GLOSSARY.md` and page. Set `"glossary_core": false` in `config.json` to leave the core terms out. A map may also cite any library source as evidence without registering it again.

## Citation network (generated)

`scripts/provenance.py` scans each source's text for the organisations listed in the map's `config.json`
under `organisations`. A hit next to attribution words (*according to*, *estimates*, *reported*…) counts
as `cites`, otherwise `mentions`. These become the `citations` table and the Sources view. Add an
organisation with one entry: `"usgs": {"name": "USGS", "kind": "government", "pattern": "USGS|U\\.S\\. Geological Survey"}`.
The pattern is a case-insensitive regular expression; wrap an acronym that is also a word in `(?-i:...)`.

## Validator rules

1. Every referenced id exists, and every node type and relation is defined in `config.json`.
2. Every structural edge and causal link has at least one piece of evidence.
3. Every piece of evidence points to a registered source with a valid confidence level.
4. Every loop closes, and its type matches the parity of its negative links.

Warnings (not errors): a node without an `insight`, a structural node without `column`/`band`, or without evidence of its own.

## How to add something

1. Register the source in `sources.json` (lowercase id with hyphens, including the year).
2. Save its PDF as `maps/<name>/sources/pdf/<id>.pdf`.
3. Add the node or edge with its `evidence`.
4. Run `python3 scripts/build.py maps/<name>` and open `maps/<name>/site/index.html`.

## Map configuration (`config.json`)

| field | meaning |
|---|---|
| `title`, `search_description` | page title and a one-paragraph description for search |
| `meta`, `headline`, `lede` | the header: small line, big headline, one-paragraph summary |
| `intro` | header columns: `{"Column title": ["item", …]}` |
| `start` | `{"node": "<id>", "note": "…"}`: the node selected on load and a line about it |
| `author` | `{"name", "url"}`: shown as a quiet "Made by" line at the bottom of the page |
| `repo` | the GitHub URL; used for PDF links and `{repo}` in texts |
| `namespace` | the RDF namespace for the Turtle export |
| `featured` | `true` for the one map also written to `docs/index.html` and `learn/00-glossary.md` |
| `layout` | `columns`, `bands` (`{name: 0–1 height}`), `flow_label` for the legend, and a `note` describing the layout |
| `node_types` | `{type: {"label", "color"}}`; keep `variable` for causal variables |
| `relations` | `{rel: {"label", "flow", "style"}}` |
| `organisations` | organisations to detect in source texts (see above) |
| `notes.sources` | a paragraph for the Sources view |
| `process` | `intro` and `steps` (`[["title", "text"], …]`) for the "How this map was built" band |

Texts accept a tiny, safe Markdown: `**bold**`, `` `code` ``, `[text](url)` and `{repo}`.
