# 3 · Knowledge graphs and agentic systems

## Why they belong together

A language model is good at reading and writing, but it has no structured, verifiable memory. A knowledge graph is the opposite: structured, verifiable and with provenance, but costly to build. Recent work proposes combining them in three directions (Pan et al., 2024):

1. **KG-enhanced LLM:** the agent queries the graph before answering, to ground itself and cite.
2. **LLM-built KG:** the agent reads reports and extracts entities, relations and evidence.
3. **Synergy:** the agent reasons over the graph (paths, loops) and updates it.

## How this repository was built (and its agentic version)

This map was made with a workflow that is already agentic, with a human in the loop:

| Step | What happened here | Automated version |
|---|---|---|
| 1. Search | Web searches driven by questions | Agent with a search tool (ReAct pattern, Yao et al., 2023) |
| 2. Extraction | Claims written by hand with their source | LLM extracts `{subject, relation, object, quote, source}` against the ontology |
| 3. Validation | `build.py`: references, evidence, loop sign rule | Same validator as a tool: the agent fixes until it passes |
| 4. Human review | You review and download the PDFs | Review queue: nothing enters the graph without approval |
| 5. Querying | Visualization and Cypher/SPARQL | The agent translates questions into graph queries |

The key idea: **the ontology and the validator are the agent's contract.** An agent without a schema produces text. One with a schema and a validator produces knowledge you can check.

## GraphRAG

In classic RAG, the agent retrieves text chunks by similarity. In **GraphRAG** (Edge et al., 2024), you first build an entity graph from the documents, cluster it into communities and summarise each community. That makes it possible to answer global questions ("what are the main themes?") that chunk-based RAG handles poorly.

You can try something similar with this repo: the PDFs in `maps/chips/sources/pdf/` are the corpus, and `graph.json` is the curated graph to compare an agent's extraction against.

## The graph as an agent's memory

Agents with long-term memory usually store facts as loose text. Storing them as a graph with provenance makes it possible to answer "why do you believe this?" and "what changes if this source turns out to be wrong?". That impact analysis is the same downstream traversal the "Simulate its removal" button performs, applied to sources instead of suppliers.

## Suggested exercises

1. **Assisted extraction:** give Claude a PDF from `maps/chips/sources/pdf/` and the ontology in `docs/ontology.md`. Ask for new claims in the `graph.json` format. Run the result through `build.py`.
2. **Contradiction detection:** ask an agent to find edges whose evidence conflicts (example: c26). How many does it find?
3. **Periodic updates:** schedule a monthly task that searches for news on export controls and proposes changes to the graph as a pull request.
4. **Natural-language question:** "What would happen to Chinese accelerator output if CXMT doubled its HBM?". The agent should use constraint K1, not just give an opinion.

## References

- Pan, S., Luo, L., Wang, Y., Chen, C., Wang, J., & Wu, X. (2024). Unifying Large Language Models and Knowledge Graphs: A Roadmap. *IEEE TKDE*. arXiv:2306.08302.
- Edge, D., et al. (2024). From Local to Global: A Graph RAG Approach to Query-Focused Summarization. arXiv:2404.16130.
- Yao, S., et al. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. *ICLR*. arXiv:2210.03629.
- Lewis, P., et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. *NeurIPS*. arXiv:2005.11401.
- Hogan, A., et al. (2021). Knowledge Graphs. *ACM Computing Surveys*, 54(4).
