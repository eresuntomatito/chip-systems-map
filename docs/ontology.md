# Ontology and data format

Main file: `data/graph.json`. Sources: `data/sources.json`. Everything is validated with `python3 scripts/build.py`.

## Nodes

```json
{"id": "cowos", "label": "Advanced packaging (CoWoS)", "type": "technology",
 "region": "TW", "desc": "…", "chokepoint": true,
 "evidence": [{"source": "<id from sources.json>", "claim": "…", "confidence": "high|medium|low"}]}
```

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
