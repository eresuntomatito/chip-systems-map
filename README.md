# Cadena global de chips e IA: mapa de sistemas

Un mapa de sistemas del ecosistema de semiconductores para IA (actores, cuellos de botella, políticas y ciclos de retroalimentación) construido como un **knowledge graph con evidencia**. Cada nodo y cada flecha están respaldados por una fuente pública, con su PDF guardado en el repositorio.

Es también un proyecto de aprendizaje en tres frentes:

| Guía | Tema |
|---|---|
| [`learn/01-pensamiento-sistemico.md`](learn/01-pensamiento-sistemico.md) | Ciclos causales, R/B, retrasos, arquetipos, teoría de restricciones, puntos de apalancamiento |
| [`learn/02-knowledge-graphs.md`](learn/02-knowledge-graphs.md) | RDF vs. grafo de propiedades, ontología, procedencia, centralidad, Cypher y SPARQL |
| [`learn/03-sistemas-agenticos.md`](learn/03-sistemas-agenticos.md) | KG + LLM, GraphRAG, el grafo como memoria y contrato de un agente |

## Qué contiene

```
data/graph.json        nodos, relaciones, enlaces causales, ciclos y restricciones
data/sources.json      registro de fuentes (30) con URL y forma de obtener el PDF
sources/pdf/           respaldo en PDF de cada fuente  →  ver SOURCES_TO_DOWNLOAD.md
scripts/build.py       valida, calcula métricas, exporta y arma la visualización
viz/index.html         visualización interactiva (D3.js), un solo archivo
exports/               el mismo grafo en Turtle (RDF), Cypher (Neo4j) y CSV
docs/ontology.md       tipos de nodo, relaciones y reglas del validador
```

## Uso

```bash
python3 scripts/build.py      # solo librería estándar de Python 3.9+
open viz/index.html           # o publica docs/ con GitHub Pages
```

El build se detiene con error si una arista no tiene evidencia, si una fuente no está registrada o si un ciclo declarado como reforzador (R) tiene en realidad polaridad de balance (B).

## Las vistas

- **Estructura:** quién provee, fabrica, financia o restringe a quién. El tamaño del nodo indica su intermediación y el borde rosa, un cuello de botella. "Simular que desaparece" muestra qué nodos pierden insumo aguas abajo.
- **Ciclos causales:** siete ciclos (R1 volante de la demanda de IA, B1 límite del empaquetado, R2 espiral de sustitución, R3 erosión de ingresos, B2 cerrar las fugas, R5 gato y ratón, R4 chips contra minerales).
- **Restricciones:** K1, la producción de Ascend limitada por HBM, y K2, los aceleradores occidentales limitados por CoWoS.

Cada selección muestra su evidencia y la consulta equivalente en Cypher y SPARQL.

## Respaldo de fuentes

Cada fuente se guarda como `sources/pdf/<id>.pdf`. Al correr el build se registra su hash SHA-256 en `sources/manifest.json`, de modo que queda fijada la versión exacta que respalda el mapa aunque la página original cambie. La lista de pendientes se regenera en `SOURCES_TO_DOWNLOAD.md`.

> Ojo al compartir: los PDF de reportes institucionales (CSET, SIA, CRS, UI) suelen poder redistribuirse; los artículos de prensa guardados con "Imprimir → PDF" son para uso personal. Si el repo será público, considera dejar `sources/pdf/` fuera de git (está comentado en `.gitignore`) y conservar solo `manifest.json` con los hashes.

## Confianza y límites

- **Alta:** reporte institucional o dato oficial. **Media:** análisis especializado. **Baja:** estimación o rumor de industria.
- Las estimaciones de producción china (Ascend, HBM de CXMT) varían mucho entre fuentes: de ~2 a ~7 millones de pilas HBM para 2026.
- Las polaridades son cualitativas: el mapa explica estructura, no predice magnitudes.
- Corte de datos: 15 de diciembre de 2026.

## Licencia

Datos y textos bajo CC BY 4.0; código bajo MIT. Las fuentes citadas pertenecen a sus autores.
