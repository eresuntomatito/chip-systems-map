# 2 · Knowledge graphs: qué son y cómo está construido este

## Definición

Un knowledge graph (KG) es un grafo de datos que acumula conocimiento del mundo real: los **nodos** representan entidades y las **aristas**, relaciones entre ellas (Hogan et al., 2021). Lo que lo distingue de un simple diagrama es que tiene:

1. **Ontología o esquema:** qué tipos de cosas y de relaciones existen.
2. **Identificadores estables:** cada entidad tiene un id que no cambia (`asml`, `cowos`).
3. **Procedencia:** de dónde sale cada afirmación.
4. **Capacidad de consulta y razonamiento:** se le pueden hacer preguntas.

## Dos formas de modelar el mismo conocimiento

| | RDF (W3C) | Grafo de propiedades (Neo4j) |
|---|---|---|
| Unidad | Tripleta `sujeto · predicado · objeto` | Nodos y relaciones con propiedades |
| Consulta | SPARQL | Cypher / GQL (ISO 2024) |
| Fuerte en | Interoperabilidad, vocabularios compartidos, razonamiento | Consultas de caminos, desarrollo ágil |
| Propiedades en aristas | Requiere reificación o RDF-star | Nativo |

`scripts/build.py` exporta el mismo grafo a los dos formatos (`exports/graph.ttl` y `exports/graph.cypher`) para que compares.

**Un caso concreto:** queremos decir que "CoWoS produce aceleradores, según Tom's Hardware, con confianza alta".
- En Cypher es una propiedad de la relación: `(cowos)-[:PRODUCES {sources:[...]}]->(accelerators)`.
- En RDF, una tripleta no puede tener propiedades, así que creamos un nodo `cm:e17 a cm:Claim` que apunta al sujeto, al predicado, al objeto y a sus fuentes. Esto se llama **reificación** o patrón de relación n-aria.

## La ontología de este mapa

Ver `docs/ontology.md`. En resumen:
- **Tipos de nodo:** `company`, `government`, `technology`, `resource`, `policy`, `variable`.
- **Relaciones estructurales:** `supplies`, `produces`, `enables`, `input_to`, `designs_for`, `funds`, `restricts`, `enacts`, `licenses`, `pressures`.
- **Relación causal:** `causes` con polaridad `+/−`.
- **Evidencia:** toda arista lleva `[{source, claim, confidence}]`, y cada `source` tiene un PDF en `sources/pdf/`.

Esta es una decisión de diseño importante: **ninguna arista sin evidencia**. El validador falla si encuentra una.

## Análisis de grafos que ya calcula el repo

- **Grado:** cuántas conexiones tiene un nodo.
- **Intermediación (betweenness):** fracción de caminos más cortos que pasan por un nodo (Freeman, 1977; algoritmo de Brandes, 2001). Es una forma de medir candidatos a cuello de botella.
- **Alcance aguas abajo:** qué nodos pierden insumo si este desaparece (cierre transitivo sobre relaciones de flujo). Esto es el botón "Simular que desaparece".

**Observa:** los Controles de EE. UU. salen con la mayor intermediación, por encima de TSMC. No es porque fabriquen algo, sino porque conectan muchos actores mediante relaciones `restricts`. La centralidad depende de qué tipos de arista incluyes. Ejercicio: modifica `metrics()` para calcularla solo sobre relaciones de flujo y compara el ranking.

## Consultas de ejemplo

```cypher
// ¿Qué depende, directa o indirectamente, de ASML?
MATCH (a {id:'asml'})-[:SUPPLIES|PRODUCES|ENABLES|INPUT_TO|FUNDS*1..]->(m)
RETURN DISTINCT m.label;

// ¿Qué relaciones se apoyan en una sola fuente de confianza baja?
MATCH ()-[r]->() WHERE size(r.sources) = 1 RETURN r.id, r.sources;

// Ciclos causales que pasan por la severidad de controles
MATCH p=(v {id:'v_control_strength'})-[:CAUSES*2..6]->(v)
RETURN [n IN nodes(p) | n.label];
```

```sparql
PREFIX cm: <https://example.org/chipmap/>
PREFIX dct: <http://purl.org/dc/terms/>
# ¿Qué fuentes respaldan afirmaciones sobre HBM?
SELECT DISTINCT ?title WHERE {
  ?c a cm:Claim ; cm:supportedBy ?s .
  { ?c cm:subject cm:hbm } UNION { ?c cm:object cm:hbm }
  ?s dct:title ?title .
}
```

Para probarlas: Neo4j Aura Free o Neo4j Desktop (Cypher); Apache Jena Fuseki, o `rdflib` en Python (SPARQL).

## Referencias

- Hogan, A., et al. (2021). Knowledge Graphs. *ACM Computing Surveys*, 54(4). arXiv:2003.02320.
- Ehrlinger, L., & Wöß, W. (2016). Towards a Definition of Knowledge Graphs. *SEMANTiCS (Posters)*.
- W3C (2014). *RDF 1.1 Concepts and Abstract Syntax*. W3C (2013). *SPARQL 1.1 Query Language*.
- Angles, R., et al. (2017). Foundations of Modern Query Languages for Graph Databases. *ACM Computing Surveys*, 50(5).
- Freeman, L. C. (1977). A Set of Measures of Centrality Based on Betweenness. *Sociometry*, 40(1).
- Brandes, U. (2001). A Faster Algorithm for Betweenness Centrality. *Journal of Mathematical Sociology*, 25(2).
- Barabási, A.-L. (2016). *Network Science*. Cambridge University Press (libre en networksciencebook.com).
