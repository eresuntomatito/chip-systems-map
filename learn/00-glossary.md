# Glossary

Key terms for reading this map and for building maps like it. Each definition is written in plain
words and cites where the concept comes from; *In this map* points to where you can see it.
Generated from the map's `data/glossary.json` by `scripts/build.py`; edit the JSON, not this file.

Sections: [Systems basics](#systems-basics) · [Causal loop diagrams](#causal-loop-diagrams) · [Archetypes and traps](#archetypes-and-traps) · [Constraints and leverage](#constraints-and-leverage) · [Networks and evidence](#networks-and-evidence) · [Building a map (method)](#building-a-map-method) · [Knowledge graphs](#knowledge-graphs)

## Systems basics

**System**

A set of interconnected elements organised in a way that produces a characteristic pattern of behaviour over time. A system is more than its parts: its behaviour comes from how the parts are connected.

*In this map:* The whole map: the chip supply chain is treated as one system whose shortages and escalations come from its structure.

*Source:* Meadows (2008), ch. 1, The Basics — “is an interconnected set of elements that is coherently organized in a way that achieves something” ✓; Forrester (1961), ch. 1

**Model boundary**

The line between what a model explains (endogenous variables) and what it takes as given (exogenous inputs). Where you draw it decides which behaviours the model can explain.

*In this map:* China's long-term catch-up strategy sits outside the loops: it drives substitution independently of export controls (see R2). (`R2`, `cn_gov`)

*Source:* Sterman (2000), ch. 3, The Modeling Process (model boundary chart)

**Stock and flow**

A stock is an accumulation that can be measured at a point in time (inventory, capacity, money); flows are the rates that fill or drain it. Stocks give systems memory and inertia.

*In this map:* Not drawn explicitly: causal loop diagrams hide stocks. Fab capacity, HBM stockpiles and installed compute are stocks behind several links (e.g. the stockpiled HBM in e25). (`e25`, `c3`)

*Source:* Meadows (2008), ch. 1, The Basics — “Stocks are the elements of the system that you can see, feel, count, or measure at any given time” ✓; Sterman (2000), ch. 6, Stocks and Flows

**Mental model**

The simplified picture of how something works that a person carries in their head and acts on. Formal models are a way to make mental models explicit, testable and shareable.

*In this map:* This repository is a mental model of the chip ecosystem made explicit, with every assumption tied to evidence.

*Source:* Senge (1990), ch. 1 — “Mental models are deeply ingrained assumptions, generalizations, or even pictures or images that influence how we understand the world and how we take action” ✓; Sterman (2002), p. 501 — “requires the use of formal models and simulations to test our mental models and develop our intuition about complex systems” ✓

## Causal loop diagrams

**Causal loop diagram (CLD)**

A diagram of variables connected by arrows that show causal influence, each marked with a polarity. Closed chains of arrows form feedback loops.

*In this map:* The Causal loops view.

*Source:* Sterman (2000), ch. 5, Causal Loop Diagrams; Richardson (1991), on loop polarity

**Link polarity**

The sign of a causal arrow. Positive (+): if the cause rises, the effect rises above what it would otherwise have been. Negative (−): if the cause rises, the effect falls below what it would otherwise have been.

*In this map:* Every causal link: e.g. export control severity → compute available to China is negative (c11). (`c11`, `c12`)

*Source:* Sterman (2000), ch. 5; Richardson (1991), on loop polarity

**Feedback loop**

A closed chain of causal links in which a change eventually feeds back to influence itself. Feedback is the source of most dynamic behaviour in systems.

*In this map:* All seven loops (R1–R5, B1, B2).

*Source:* Meadows (2008), ch. 1, The Basics — “A feedback loop is formed when changes in a stock affect the flows into or out of that same stock” ✓; Forrester (1961), ch. 2; Lane (1997), p. 1037 (on Forrester 1961) — “linked by information feedback loops involving delays and non-linear relationships” ✓

**Reinforcing loop (R)**

A feedback loop that amplifies change in whatever direction it starts: growth breeds growth, decline breeds decline. It has an even number of negative links.

*In this map:* R1, the AI demand flywheel; R2, the substitution spiral. (`R1`, `R2`)

*Source:* Sterman (2000), ch. 5; Meadows (2008), ch. 1, The Basics — “A reinforcing feedback loop enhances whatever direction of change is imposed on it” ✓

**Balancing loop (B)**

A feedback loop that counteracts change and pushes a variable towards a goal or limit. It has an odd number of negative links.

*In this map:* B1, the packaging bottleneck; B2, closing the gap. (`B1`, `B2`)

*Source:* Sterman (2000), ch. 5; Meadows (2008), ch. 1, The Basics — “Balancing feedback loops are goal-seeking or stability-seeking” ✓

**Delay**

Time between a cause and its effect. Delays in balancing loops cause overshoot and oscillation; people routinely underestimate them.

*In this map:* Links marked ‖: new packaging capacity takes years to arrive (c3, c7), and Chinese capability builds slowly (c13). (`c3`, `c7`, `c13`)

*Source:* Sterman (2000), ch. 11, Delays; Meadows (2008), ch. 2, A Brief Visit to the Systems Zoo — “A delay in a balancing feedback loop makes a system likely to oscillate” ✓

**Loop dominance**

At any moment some loops drive a system's behaviour more strongly than others. As conditions change, dominance can shift from one loop to another, and the system's behaviour changes with it.

*In this map:* R1 (the demand flywheel) dominates while capacity is ample; when CoWoS and HBM run short, B1 (the bottleneck) takes over and growth stalls until new capacity arrives. (`R1`, `B1`)

*Source:* Meadows (2008), ch. 2, A Brief Visit to the Systems Zoo — “This behavior is an example of shifting dominance of feedback loops” ✓

**Goal-seeking behaviour**

The behaviour a balancing loop produces: a gap between the desired and actual state triggers corrective action that closes the gap.

*In this map:* B2: when Chinese compute exceeds what the US accepts, controls tighten. (`B2`)

*Source:* Sterman (2000), ch. 4, Structure and Behavior of Dynamic Systems; Meadows (2008), ch. 1, The Basics — “This kind of stabilizing, goal-seeking, regulating loop is called a balancing feedback loop” ✓

## Archetypes and traps

**System archetype**

A recurring combination of loops that produces a recognisable pattern of behaviour across very different domains. Recognising one suggests where to intervene.

*In this map:* Each loop is tagged with its archetype.

*Source:* Senge (1990), ch. 6 and appendix 2, Systems Archetypes; Kim (1994), whole volume; Branz et al. (2021), p. 1 — “System archetypes are visual descriptions of generic, recurring system structures in the form of Causal Loop Diagrams” ✓

**Limits to growth**

A reinforcing process drives growth until it runs into a balancing process that slows or stops it. Pushing harder on growth does not help; the leverage is in the limit.

*In this map:* R1 (AI demand) runs into B1 (CoWoS and HBM capacity). (`R1`, `B1`)

*Source:* Senge (1990), ch. 6; Meadows (2008), ch. 2, A Brief Visit to the Systems Zoo — “Neither renewable nor nonrenewable limits to growth allow a physical stock to grow forever” ✓; Branz et al. (2021), archetype #5 — “archetype illustrates a reinforcing growth loop: as more effort is applied, performance improves” ✓

**Escalation**

Two parties each respond to the other's actions as a threat, so each move provokes a stronger counter-move. A reinforcing loop made of two balancing intentions.

*In this map:* R2 (controls vs. substitution), R4 (chips vs. minerals), R5 (cat and mouse). (`R2`, `R4`, `R5`)

*Source:* Senge (1990), appendix 2; Meadows (2008), ch. 5, System Traps

**Fixes that fail**

A fix relieves a symptom in the short term but has side effects that, after a delay, worsen the original problem.

*In this map:* R3, incumbent revenue erosion: a hypothesis the evidence currently contests. (`R3`)

*Source:* Senge (1990), appendix 2; Kim (1994), whole volume; Branz et al. (2021), archetype #2 — “archetype describes attempts to address a problem through a short-term fix” ✓

**Policy resistance**

The tendency of interventions to be delayed, diluted or defeated by the system's response to the intervention itself, because other actors pursue their own goals.

*In this map:* Workarounds (smuggling, remote access, 'compliant' chips) blunting export controls: R5 and c20. (`R5`, `c20`)

*Source:* Sterman (2002), p. 3 — “policy resistance, the tendency for interventions to be defeated by the response of the system to the intervention itself” ✓; Sterman (2000), ch. 1; Meadows (2008), ch. 5, System Traps

**Counterintuitive behaviour**

Complex systems often respond to policies in the opposite way from what intuition predicts, because cause and effect are separated in time and space.

*In this map:* Controls meant to slow China's chip industry can accelerate its innovation effort (R2, Liu et al. 2026). (`R2`, `c12`)

*Source:* Forrester (1971), whole article; Sterman (2002), p. 5 — “the often counterintuitive behavior of complex systems that emerges from the interactions of the agents over time” ✓

## Constraints and leverage

**Constraint (binding constraint)**

The single resource that limits a system's throughput at a given time. Improving anything other than the constraint does not raise output.

*In this map:* K1: Ascend output is limited by HBM, not by SMIC's fab capacity; K2: Western accelerators were limited by CoWoS. (`K1`, `K2`)

*Source:* Goldratt et al. (1984), whole book (Theory of Constraints)

**Leverage point**

A place in a system where a small change can produce a large shift in behaviour. Meadows ranks them from weak (numbers, parameters) to strong (rules, goals, paradigms).

*In this map:* The policies in the map (controls, Big Fund, CHIPS Act, MATCH Act) act at different leverage points; see the exercise in learn/01. (`us_controls`, `big_fund`, `chips_act`)

*Source:* Meadows (1999), whole essay — “Leverage points are points of power” ✓; Meadows (2008), ch. 6, Leverage Points

**Network hub**

A node far more connected than others. Real-world networks tend to be asymmetric, with a few hubs that many flows pass through.

*In this map:* TSMC, ASML and the HBM makers; in the source map, Reuters and Bloomberg as cited organisations. (`tsmc`, `asml`, `hbm_makers`)

*Source:* Farrell et al. (2019), p. 46 — “and are far more connected than others” ✓

**Chokepoint (chokepoint effect)**

A hub that is hard to bypass. The chokepoint effect is a state's ability, through jurisdiction over such a hub, to cut off or penalise others' use of it.

*In this map:* Nodes with a pink ring: EUV, HBM, CoWoS, minerals, EDA. (`euv`, `hbm`, `cowos`, `minerals`, `eda`)

*Source:* Farrell et al. (2019), pp. 55–58 — “involves privileged states' capacity to limit or penalize use of hubs by” ✓

**Weaponized interdependence**

The use, by states with jurisdiction over central nodes of global economic networks, of those nodes to gather information or deny access to adversaries.

*In this map:* US export controls on chips and equipment, and China's controls on gallium, germanium and rare earths. (`us_controls`, `cn_mineral_controls`)

*Source:* Farrell et al. (2019), whole article; Lehdonvirta et al. (2025), whole article (application to cloud data centres)

## Networks and evidence

**Betweenness centrality**

The share of shortest paths between all pairs of nodes that pass through a given node. High betweenness marks brokers and potential bottlenecks.

*In this map:* Node size in the Structure view.

*Source:* Freeman (1977), whole article

**Provenance**

A record of where a piece of information came from and how it was produced, so that its trustworthiness can be assessed.

*In this map:* Every claim's source, quote, page and verification status.

*Source:* Group (2013), W3C Recommendation

**Independence of evidence**

Two sources corroborate a claim only if one is not simply repeating the other. When reports echo a single origin, apparent agreement is really one source counted several times (circular reporting).

*In this map:* K1: The Substrate's HBM estimate leans on SemiAnalysis. (`K1`)

*Source:* none yet. This term needs a citation (see `EVIDENCE_GAPS.md`).

## Building a map (method)

**Dynamic hypothesis**

A working theory that explains a problem's behaviour in terms of the system's feedback structure. You state it early, then test and revise it against evidence.

*In this map:* Each loop is a dynamic hypothesis. R3 shows the method working: evidence turned it from a claim into a contested hypothesis. (`R3`, `R2`)

*Source:* Sterman (2000), ch. 3, The Modeling Process

**Reference mode**

A graph of how key variables actually behaved over time (and might behave in future). It anchors a model to the pattern it must explain.

*In this map:* Not yet in this map, and a natural next step: e.g. SMIC advanced capacity, CoWoS capacity or Nvidia's China revenue, year by year.

*Source:* Sterman (2000), ch. 3, The Modeling Process

**Ontology**

An explicit specification of the concepts a model uses: which kinds of things exist and which relationships can hold between them. It is the contract every new piece of data must follow.

*In this map:* docs/ontology.md: six node types, ten structural relations, causal links with polarity.

*Source:* Gruber (1993), whole article; Hogan et al. (2021), §4, Schema, Identity, Context

**Schema validation**

Checking data automatically against rules it must satisfy (required fields, allowed values, references that must exist). It turns modelling conventions into errors a machine can catch.

*In this map:* scripts/build.py: no edge without evidence, every id must exist, every loop's R/B type must match its signs.

*Source:* Group (2017), W3C Recommendation; Hogan et al. (2021), §3, validation

**Citation analysis**

Studying who cites whom to trace how ideas and evidence travel, and to see which sources a field depends on.

*In this map:* The Sources view and exports/sources.sqlite.

*Source:* Garfield (1955), whole article

**Force-directed layout**

A way of drawing graphs by simulating physics: nodes repel each other, edges act as springs, and the picture settles where forces balance. Extra forces can pull nodes into meaningful positions.

*In this map:* All three views; the Structure view adds forces that pull nodes into supply-chain columns and East/West bands.

*Source:* Fruchterman et al. (1991), whole article; Bostock et al. (2011), whole article (the D3 library used here)

## Knowledge graphs

**Knowledge graph**

A graph of data intended to accumulate knowledge about the real world, with entities as nodes, relations as edges, a schema, stable identifiers and provenance.

*In this map:* data/graph.json plus data/sources.json.

*Source:* Hogan et al. (2021), §1, Introduction

**Triple (RDF)**

The basic unit of the RDF standard: subject · predicate · object, each identified by a URI. A set of triples is a graph that any RDF tool can query with SPARQL.

*In this map:* exports/graph.ttl; each edge panel shows its triple.

*Source:* Group (2014), §3, RDF Graphs

**Property graph**

A graph model in which nodes and relationships both carry key–value properties. Queried with Cypher or the ISO GQL standard; used by databases such as Neo4j.

*In this map:* exports/graph.cypher; evidence sits directly on relationships as properties.

*Source:* Angles et al. (2017), §2, data models — “property graphs, where nodes and edges can further have attributes” ✓

**Reification**

Turning a statement into a node so you can say things about it: who claims it, from which source, with what confidence. RDF needs it because a plain triple cannot carry properties.

*In this map:* Every edge becomes a cm:Claim node with cm:supportedBy links in exports/graph.ttl.

*Source:* Hogan et al. (2021), §3, Deductive knowledge / §4 Context

**GraphRAG**

Retrieval-augmented generation in which a language model first builds or uses a graph of entities and their relations, then answers from that structure rather than from loose text chunks.

*In this map:* The sources/text corpus plus graph.json is a small, human-curated version of this setup; see learn/03.

*Source:* Edge et al. (2024), whole paper

## References

- Aidan Hogan, Eva Blomqvist, Michael Cochez et al. (2021). *Knowledge Graphs*. ACM Computing Surveys 54(4). https://arxiv.org/abs/2003.02320
- Daniel H. Kim (1994). *Systems Archetypes I: Diagnosing Systemic Issues and Designing High-Leverage Interventions*. Pegasus Communications. https://scholar.google.com/scholar?q=Systems+Archetypes+I:+Diagnosing+Systemic+Issues+and+Designing+High-Leverage+Interventions
- Darren Edge, Ha Trinh, Newman Cheng et al. (2024). *From Local to Global: A Graph RAG Approach to Query-Focused Summarization*. arXiv preprint. https://arxiv.org/abs/2404.16130
- David C. Lane (1997). *Review of Industrial Dynamics (J. W. Forrester)*. Journal of the Operational Research Society 48(10). https://doi.org/10.1057/palgrave.jors.2600946
- Donella H. Meadows (1999). *Leverage Points: Places to Intervene in a System*. Sustainability Institute. https://donellameadows.org/archives/leverage-points-places-to-intervene-in-a-system/
- Donella H. Meadows (ed. Diana Wright) (2008). *Thinking in Systems: A Primer*. Chelsea Green. https://scholar.google.com/scholar?q=Thinking+in+Systems:+A+Primer
- Eliyahu M. Goldratt, Jeff Cox (1984). *The Goal: A Process of Ongoing Improvement*. North River Press. https://scholar.google.com/scholar?q=The+Goal:+A+Process+of+Ongoing+Improvement
- Eugene Garfield (1955). *Citation Indexes for Science*. Science 122(3159). https://scholar.google.com/scholar?q=Citation+Indexes+for+Science
- George P. Richardson (1991). *Feedback Thought in Social Science and Systems Theory*. University of Pennsylvania Press. https://scholar.google.com/scholar?q=Feedback+Thought+in+Social+Science+and+Systems+Theory
- Henry Farrell, Abraham L. Newman (2019). *Weaponized Interdependence: How Global Economic Networks Shape State Coercion*. International Security 44(1). https://doi.org/10.1162/isec_a_00351
- Jay W. Forrester (1961). *Industrial Dynamics*. MIT Press. https://scholar.google.com/scholar?q=Industrial+Dynamics
- Jay W. Forrester (1971). *Counterintuitive behavior of social systems*. Technology Review 73(3). https://scholar.google.com/scholar?q=Counterintuitive+behavior+of+social+systems
- John D. Sterman (2002). *All models are wrong: reflections on becoming a systems scientist*. System Dynamics Review 18(4). https://doi.org/10.1002/sdr.261
- John D. Sterman (2002). *System Dynamics: Systems Thinking and Modeling for a Complex World*. MIT Engineering Systems Division, Working Paper ESD-WP-2003-01.13. https://dspace.mit.edu/handle/1721.1/102741
- John D. Sterman (2000). *Business Dynamics: Systems Thinking and Modeling for a Complex World*. McGraw-Hill. https://scholar.google.com/scholar?q=Business+Dynamics:+Systems+Thinking+and+Modeling+for+a+Complex+World
- Linton C. Freeman (1977). *A Set of Measures of Centrality Based on Betweenness*. Sociometry 40(1). https://doi.org/10.2307/3033543
- Michael Bostock, Vadim Ogievetsky, Jeffrey Heer (2011). *D3: Data-Driven Documents*. IEEE Transactions on Visualization and Computer Graphics 17(12). https://scholar.google.com/scholar?q=D3:+Data-Driven+Documents
- Mikayla Branz, Allie Farrell, Min Hu, William Liem, Ellis Ballard (2021). *System Archetypes*. Social System Design Lab, Washington University in St. Louis. https://openscholarship.wustl.edu/ssdl/
- Peter M. Senge (1990). *The Fifth Discipline: The Art and Practice of the Learning Organization*. Doubleday. https://scholar.google.com/scholar?q=The+Fifth+Discipline:+The+Art+and+Practice+of+the+Learning+Organization
- Renzo Angles, Marcelo Arenas, Pablo Barceló, Aidan Hogan, Juan Reutter, Domagoj Vrgoč (2017). *Foundations of Modern Query Languages for Graph Databases*. ACM Computing Surveys 50(5). https://scholar.google.com/scholar?q=Foundations+of+Modern+Query+Languages+for+Graph+Databases
- Thomas M. J. Fruchterman, Edward M. Reingold (1991). *Graph drawing by force-directed placement*. Software: Practice and Experience 21(11). https://scholar.google.com/scholar?q=Graph+drawing+by+force-directed+placement
- Thomas R. Gruber (1993). *A translation approach to portable ontology specifications*. Knowledge Acquisition 5(2). https://scholar.google.com/scholar?q=A+translation+approach+to+portable+ontology+specifications
- Vili Lehdonvirta, Boxi Wú, Zoe Hawkins (2025). *Weaponised interdependence in a bipolar world: how economic forces and security interests shape the global reach of US and Chinese cloud data centres*. Review of International Political Economy 32(5). https://doi.org/10.1080/09692290.2025.2489077
- W3C Provenance Working Group (2013). *PROV-O: The PROV Ontology*. W3C Recommendation. https://www.w3.org/TR/prov-o/
- W3C RDF Data Shapes Working Group (2017). *Shapes Constraint Language (SHACL)*. W3C Recommendation. https://www.w3.org/TR/shacl/
- W3C RDF Working Group (2014). *RDF 1.1 Concepts and Abstract Syntax*. W3C Recommendation. https://www.w3.org/TR/rdf11-concepts/
