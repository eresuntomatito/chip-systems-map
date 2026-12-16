# 2 · Knowledge graphs: what they are and how this one is built

## Definition

A knowledge graph (KG) is a graph of data meant to accumulate knowledge about the real world: **nodes** represent entities and **edges** represent relations between them (Hogan et al., 2021). What sets it apart from a plain diagram is that it has:

1. **An ontology or schema:** which kinds of things and relations exist.
2. **Stable identifiers:** each entity has an id that does not change (`asml`, `cowos`).
3. **Provenance:** where each claim comes from.
4. **Queryability and reasoning:** you can ask it questions.

## Two ways to model the same knowledge

| | RDF (W3C) | Property graph (Neo4j) |
|---|---|---|
| Unit | Triple `subject · predicate · object` | Nodes and relationships with properties |
| Query language | SPARQL | Cypher / GQL (ISO 2024) |
| Strong at | Interoperability, shared vocabularies, reasoning | Path queries, fast development |
| Properties on edges | Needs reification or RDF-star | Native |

`scripts/build.py` exports the same graph to both formats (`maps/<map>/exports/graph.ttl` and `graph.cypher`) so you can compare them.

**A concrete case:** we want to say "CoWoS produces accelerators, according to Tom's Hardware, with high confidence".
- In Cypher it is a property of the relationship: `(cowos)-[:PRODUCES {sources:[...]}]->(accelerators)`.
- In RDF a triple cannot carry properties, so we create a node `cm:e17 a cm:Claim` that points to the subject, predicate, object and its sources. This is called **reification**, or the n-ary relation pattern.

## This map's ontology

See `docs/ontology.md`. In short:
- **Node types:** `company`, `government`, `technology`, `resource`, `policy`, `variable`.
- **Structural relations:** `supplies`, `produces`, `enables`, `input_to`, `designs_for`, `funds`, `restricts`, `enacts`, `licenses`, `pressures`.
- **Causal relation:** `causes` with polarity `+/−`.
- **Evidence:** every edge carries `[{source, claim, confidence}]`, and every `source` has a PDF in the map's `sources/pdf/`.

This is an important design decision: **no edge without evidence**. The validator fails if it finds one.

## Graph analysis the repo already computes

- **Degree:** how many connections a node has.
- **Betweenness:** the share of shortest paths that pass through a node (Freeman, 1977; Brandes' algorithm, 2001). One way to flag bottleneck candidates.
- **Downstream reach:** which nodes lose supply if this one disappears (transitive closure over flow relations). This is what the "Simulate its removal" button does.

**Note:** US export controls come out with the highest betweenness, above TSMC. Not because they make anything, but because they connect many actors through `restricts` relations. Centrality depends on which edge types you include. Exercise: change `metrics()` to compute it over flow relations only and compare the ranking.

## Example queries

```cypher
// What depends, directly or indirectly, on ASML?
MATCH (a {id:'asml'})-[:SUPPLIES|PRODUCES|ENABLES|INPUT_TO|FUNDS*1..]->(m)
RETURN DISTINCT m.label;

// Which relationships rest on a single source?
MATCH ()-[r]->() WHERE size(r.sources) = 1 RETURN r.id, r.sources;

// Causal loops through export control severity
MATCH p=(v {id:'v_control_strength'})-[:CAUSES*2..6]->(v)
RETURN [n IN nodes(p) | n.label];
```

```sparql
PREFIX cm: <https://example.org/chipmap/>
PREFIX dct: <http://purl.org/dc/terms/>
# Which sources back claims about HBM?
SELECT DISTINCT ?title WHERE {
  ?c a cm:Claim ; cm:supportedBy ?s .
  { ?c cm:subject cm:hbm } UNION { ?c cm:object cm:hbm }
  ?s dct:title ?title .
}
```

To try them: Neo4j Aura Free or Neo4j Desktop (Cypher); Apache Jena Fuseki, or `rdflib` in Python (SPARQL).

## Provenance and the citation graph

A KG is only as trustworthy as its provenance. This repo uses three layers, loosely following the W3C PROV model (entities, activities, agents):

1. **Claim → quote → page.** Every edge carries a paraphrased claim and a verbatim quote. The build checks the quote against the PDF and records the page, so anyone can audit it in seconds.
2. **Source → organisation.** A second graph records whom each source cites. This is classic citation analysis (Garfield, 1955), applied to grey literature: think-tank reports and news.
3. **Independence.** Two agreeing sources are only corroboration if they are independent. When one simply repeats the other, you get *circular reporting*. The map's HBM bottleneck (K1) is a live example: The Substrate's estimate leans on SemiAnalysis, so the two count as roughly one line of evidence, not two.

Each map's `EVIDENCE_GAPS.md` turns these checks into a to-do list, and its `exports/sources.sqlite` lets you query them with SQL (see `scripts/queries.sql`). Notice that the same facts are now available as a graph (Cypher, SPARQL) and as relational tables (SQL). Choosing between them is a modelling decision: graphs shine at paths and neighbourhoods, tables at aggregation.

## References

- Hogan, A., et al. (2021). Knowledge Graphs. *ACM Computing Surveys*, 54(4). arXiv:2003.02320.
- Ehrlinger, L., & Wöß, W. (2016). Towards a Definition of Knowledge Graphs. *SEMANTiCS (Posters)*.
- W3C (2014). *RDF 1.1 Concepts and Abstract Syntax*. W3C (2013). *SPARQL 1.1 Query Language*.
- Angles, R., et al. (2017). Foundations of Modern Query Languages for Graph Databases. *ACM Computing Surveys*, 50(5).
- Freeman, L. C. (1977). A Set of Measures of Centrality Based on Betweenness. *Sociometry*, 40(1).
- Brandes, U. (2001). A Faster Algorithm for Betweenness Centrality. *Journal of Mathematical Sociology*, 25(2).
- W3C (2013). *PROV-O: The PROV Ontology*. W3C Recommendation.
- Garfield, E. (1955). Citation Indexes for Science. *Science*, 122(3159), 108–111.
- Barabási, A.-L. (2016). *Network Science*. Cambridge University Press (free at networksciencebook.com).
