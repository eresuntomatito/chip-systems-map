# 3 · Knowledge graphs y sistemas agénticos

## Por qué se juntan

Un modelo de lenguaje es bueno para leer y redactar, pero no tiene una memoria estructurada ni verificable. Un knowledge graph es lo contrario: estructurado, verificable y con procedencia, pero costoso de construir. La literatura reciente propone combinarlos en tres direcciones (Pan et al., 2024):

1. **KG que mejora al LLM:** el agente consulta el grafo antes de responder, para fundamentarse y citar.
2. **LLM que construye el KG:** el agente lee reportes y extrae entidades, relaciones y evidencia.
3. **Sinergia:** el agente razona sobre el grafo (caminos, ciclos) y lo actualiza.

## Cómo se construyó este repositorio (y su versión agéntica)

Este mapa se hizo con un flujo que ya es agéntico, con un humano en el bucle:

| Paso | Lo que se hizo aquí | Versión automatizada |
|---|---|---|
| 1. Búsqueda | Búsquedas web dirigidas por pregunta | Agente con herramienta de búsqueda (patrón ReAct, Yao et al., 2023) |
| 2. Extracción | Afirmaciones redactadas a mano con su fuente | LLM que extrae `{sujeto, relación, objeto, cita, fuente}` según la ontología |
| 3. Validación | `build.py`: referencias, evidencia, regla de signos de los ciclos | Mismo validador como herramienta: el agente corrige hasta que pase |
| 4. Revisión humana | Tú revisas y descargas los PDF | Cola de revisión: nada entra al grafo sin aprobación |
| 5. Consulta | Visualización y Cypher/SPARQL | El agente traduce preguntas a consultas sobre el grafo |

La idea clave: **la ontología y el validador son el contrato del agente.** Un agente sin esquema produce texto. Uno con esquema y validador produce conocimiento que se puede verificar.

## GraphRAG

En el RAG clásico, el agente recupera fragmentos de texto por similitud. En **GraphRAG** (Edge et al., 2024), primero se construye un grafo de entidades a partir de los documentos, luego se agrupa en comunidades, y se resume cada comunidad. Así se pueden responder preguntas globales ("¿cuáles son los temas principales?") que el RAG por fragmentos responde mal.

Con este repo puedes probar algo parecido: los PDF de `sources/pdf/` son el corpus, y `graph.json` es el grafo curado contra el cual comparar lo que extraiga un agente.

## El grafo como memoria de un agente

Los agentes con memoria de largo plazo suelen guardar hechos como texto suelto. Guardarlos como grafo con procedencia permite responder "¿por qué crees esto?" y "¿qué cambia si esta fuente resulta falsa?". Ese análisis de impacto es el mismo recorrido aguas abajo que hace el botón "Simular que desaparece", pero aplicado a las fuentes.

## Ejercicios propuestos

1. **Extracción asistida:** dale a Claude un PDF de `sources/pdf/` y la ontología de `docs/ontology.md`. Pídele afirmaciones nuevas en el formato JSON de `graph.json`. Pasa el resultado por `build.py`.
2. **Detección de contradicciones:** pide a un agente que busque aristas cuyas evidencias se contradicen (ejemplo: c26). ¿Cuántas encuentra?
3. **Actualización periódica:** programa una tarea mensual que busque noticias sobre controles de exportación y proponga cambios al grafo como un *pull request*.
4. **Pregunta en lenguaje natural:** "¿Qué pasaría con la producción china de aceleradores si CXMT duplica su HBM?". El agente debería usar la restricción K1 y no solo opinar.

## Referencias

- Pan, S., Luo, L., Wang, Y., Chen, C., Wang, J., & Wu, X. (2024). Unifying Large Language Models and Knowledge Graphs: A Roadmap. *IEEE TKDE*. arXiv:2306.08302.
- Edge, D., et al. (2024). From Local to Global: A Graph RAG Approach to Query-Focused Summarization. arXiv:2404.16130.
- Yao, S., et al. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. *ICLR*. arXiv:2210.03629.
- Lewis, P., et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. *NeurIPS*. arXiv:2005.11401.
- Hogan, A., et al. (2021). Knowledge Graphs. *ACM Computing Surveys*, 54(4).
