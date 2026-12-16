# AGENTS.md: rules for AI agents working in this repository

This repository builds evidence-backed systems maps. You may be asked to add sources, extend a map, or start a new one. The rules below are the contract: the build enforces most of them, and the rest are yours to keep.

## Layout

- **Engine** (shared by every map): `scripts/`, `viz/template.html`, `learn/`, `docs/`. Don't put topic-specific content here.
- **Maps** (one folder each): `maps/<name>/` with `config.json`, `data/graph.json`, `data/sources.json`, `data/glossary.json`, `sources/`. Generated files (`site/`, `exports/`, `EVIDENCE_GAPS.md`, `SOURCES_TO_DOWNLOAD.md`, `GLOSSARY.md`, `sources/manifest.json`, `sources/.gitignore`) are rebuilt by the build: never edit them by hand.
- The schema is in [`docs/ontology.md`](docs/ontology.md), and as JSON Schemas in `schema/`. Read it before editing a map.
- Shared across maps: the core glossary (`learn/glossary.json`) and its sources (`learn/sources.json`). Change these only when the human asks, since every map uses them.

## The evidence rule

1. **No arrow without evidence.** Every structural relationship and causal link needs at least one `evidence` item: `{source, claim, quote, confidence}`.
2. **The quote is verbatim.** Copy a short passage (under ~25 words) exactly from the source text in `sources/text/<id>.txt`. Never paraphrase inside `quote`; paraphrase goes in `claim`. If no passage supports the claim, say so to the human instead of inventing one. A link that is your own inference has no quote and is marked as such in its `claim`.
3. **The source is registered.** Add it to `data/sources.json` before citing it, with an honest `kind` (`report`, `analysis`, `news`, `academic`) and `share`.
4. **Confidence follows the source**: `high` for institutional reports and official data, `medium` for specialist analysis, `low` for estimates and rumour.
5. **Contested links keep both sides.** If sources disagree, set `contested: true` and include evidence for each position.

## The vocabulary

- Use only the node types and relations defined in the map's `config.json`. To add one, add it to the config first, and tell the human why: the config is the map's ontology.
- Give every structural node a `column` and a `band` (see `layout` in the config), and an `insight`: one sentence on why it matters, drawn from its evidence.
- Declare each loop's type (R or B). The build checks it against the signs of its links.

## The build is the gate

```bash
python3 scripts/build.py maps/<name>
```

- Run it after every change. It checks the files against `schema/`, then the vocabulary, evidence and loops, and stops before generating anything if there are errors. **Errors stop you**: fix them before doing anything else. Don't weaken a check to make the build pass.
- Then read `maps/<name>/EVIDENCE_GAPS.md`. A quote marked `not-found` means it is wrong or misattributed: fix it, don't delete the check.
- Report warnings to the human rather than silencing them.

## Sources and copyright

- **Never commit a private source.** `python3 scripts/check_private.py` must pass before every commit; the build and the GitHub check run it too. PDFs and texts of sources with `"share": "private"` (news, subscription articles, journal papers, books) stay on the human's computer. Each map's `sources/.gitignore` is an allowlist written by the build; don't edit it, and never use `git add -f` on anything under `sources/`.
- Only mark a source `"share": "public"` if its licence allows redistribution (for example a government report). When unsure, leave it private and ask.
- You may not be able to download sources yourself. Ask the human for the PDF, and register it with `python3 scripts/ingest.py maps/<name>` once it is in `sources/inbox/`.

## Spreadsheets

If the human edits in a spreadsheet, round-trip through `scripts/sheet.py export|import maps/<name>` rather than hand-editing JSON they are also editing. Import is a merge by id: a row missing from a sheet deletes that object.

## Working with the human

- The human decides scope, boundary and what counts as a good source. Propose; don't decide alone.
- Say which claims are your inference and which come from a source.
- Keep commits small and describe what changed in the model, not just the files.

## Starting a new map

```bash
python3 scripts/new_map.py "Topic title"
```

Then, in order: the config's vocabulary and texts, the sources, the structure, the causal links and loops. Rebuild after each step. `maps/starter/` is the reference example.
