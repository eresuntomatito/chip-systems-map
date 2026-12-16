# Ontology and data format

Main file: `data/graph.json`. Sources: `data/sources.json`. Everything is validated with `python3 scripts/build.py`.

## Nodes

```json
{"id": "cowos", "label": "Advanced packaging (CoWoS)", "type": "technology",
 "region": "TW", "desc": "…", "insight": "One sentence: the key takeaway, shown on hover.", "chokepoint": true,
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

## Structural relations (`edges`)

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
| `org` | optional publisher organisation id (otherwise inferred) |

## Citation network (generated)

`scripts/provenance.py` scans each source's text for known organisations (`ORGS`). A hit next to
attribution words (*according to*, *estimates*, *reported*…) counts as `cites`, otherwise `mentions`.
These become the `citations` table and the Sources view. Add an organisation by adding a line to `ORGS`.

## Validator rules

1. Every referenced id exists.
2. Every structural edge and causal link has at least one piece of evidence.
3. Every piece of evidence points to a registered source with a valid confidence level.
4. Every loop closes, and its type matches the parity of its negative links.

## How to add something

1. Register the source in `sources.json` (lowercase id with hyphens, including the year).
2. Save its PDF as `sources/pdf/<id>.pdf`.
3. Add the node or edge with its `evidence`.
4. Run `python3 scripts/build.py` and open `viz/index.html`.
