# 1 · Systems thinking: the concepts behind the map

This repository uses a precise vocabulary. Each concept below comes with its academic origin and a concrete example in the chip map (`maps/chips/data/graph.json`).

## System, structure and behaviour

A system is a set of interconnected elements organised to achieve something (Meadows, 2008). The central claim of system dynamics is that **structure generates behaviour**: the shortages, escalations and rebounds we see in the chip industry are not accidents but a consequence of how the actors are connected (Forrester, 1961; Sterman, 2000).

**In the map:** the *Structure* view shows the elements and their connections. The *Causal loops* view shows the behaviour that structure produces.

## Causal loop diagrams (CLDs)

A CLD links **variables** (things that can rise or fall) with arrows that carry a **polarity**:

- `+` : if A rises, B rises (and if A falls, B falls), compared with what would have happened otherwise.
- `−` : if A rises, B falls.

Rule of thumb (Sterman, 2000, ch. 5): variables should be measurable nouns, such as "compute available to China", not actions like "China buys chips".

**In the map:** the `v_*` nodes and the `causal` list.

## Reinforcing (R) and balancing (B) loops

- **Reinforcing (R):** amplifies change. Exponential growth or collapse.
- **Balancing (B):** counteracts change and seeks a goal or a limit.

**The sign rule:** a loop with an even number of negative links is R; with an odd number it is B. `scripts/build.py` checks this for every loop. While building this map, the validator caught that the first version of "Closing the gap" (B2) was actually reinforcing, and that is how loop R5, "Cat and mouse", came about. A good illustration of why formalising pays off.

## Delays

Delays between cause and effect produce oscillation and overreaction (Sterman, 2000, ch. 17). A packaging plant takes years to build, which is why AI demand produces cycles of shortage followed by overcapacity.

**In the map:** arrows with `"delay": true`, such as c3, c7 and c13.

## System archetypes

Structural patterns that recur across very different domains (Senge, 1990; Kim, 1994):

| Archetype | Structure | Loop in the map |
|---|---|---|
| Limits to growth | An R loop runs into a B loop | R1 + B1 (AI demand vs. CoWoS) |
| Escalation | Two actors react to each other's threat | R2, R4, R5 |
| Fixes that fail | The fix has side effects that worsen the problem after a delay | R3 |
| Goal seeking | A gap triggers a correction | B2 |

## Constraints and bottlenecks

The **theory of constraints** (Goldratt, 1984) says that a system's throughput is set by its tightest constraint. Improving anything else does not help.

**In the map:** constraint K1. Ascend output = `min(SMIC dies, HBM stacks, packaging)`. If HBM is the constraint, more SMIC capacity does not change output.

In networks, a **chokepoint** is a node that carries a lot of flow and is hard to substitute. Farrell and Newman (2019) show how states that control such nodes turn them into coercive power (*weaponized interdependence*). That is exactly what the US does with EUV and HBM, and what China does with minerals.

## Leverage points

Meadows (1999) ranks places to intervene in a system from least to most effective: parameters (numbers), delays, B loops, R loops, information flows, rules, goals and paradigms. Exercise: place each policy in the map (controls, Big Fund, CHIPS Act, MATCH Act) on that scale.

## Limits of the model

"All models are wrong" (Box; Sterman, 2002). This map:
- Aggregates actors; for example, "US & Japanese equipment" hides important differences.
- Uses qualitative polarities, with no magnitudes.
- Mixes evidence of very different strength, which is why every claim carries a `confidence` level.

## References

- Forrester, J. W. (1961). *Industrial Dynamics*. MIT Press.
- Meadows, D. H. (1999). *Leverage Points: Places to Intervene in a System*. Sustainability Institute.
- Meadows, D. H. (2008). *Thinking in Systems: A Primer*. Chelsea Green.
- Senge, P. M. (1990). *The Fifth Discipline*. Doubleday.
- Kim, D. H. (1994). *Systems Archetypes I*. Pegasus Communications.
- Sterman, J. D. (2000). *Business Dynamics: Systems Thinking and Modeling for a Complex World*. McGraw-Hill.
- Sterman, J. D. (2002). All models are wrong: reflections on becoming a systems scientist. *System Dynamics Review*, 18(4).
- Goldratt, E. M. (1984). *The Goal*. North River Press.
- Farrell, H., & Newman, A. L. (2019). Weaponized Interdependence. *International Security*, 44(1), 42–79.
- Miller, C. (2022). *Chip War*. Scribner. (Historical context for the industry.)
