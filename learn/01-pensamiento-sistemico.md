# 1 · Pensamiento sistémico: los conceptos detrás del mapa

Este repositorio usa un vocabulario preciso. Cada concepto tiene su origen académico y un ejemplo concreto en `data/graph.json`.

## Sistema, estructura y comportamiento

Un sistema es un conjunto de elementos interconectados, organizado para lograr algo (Meadows, 2008). La tesis central de la dinámica de sistemas es que **la estructura genera el comportamiento**: las escaseces, las escaladas y los rebotes que vemos en la industria de chips no son accidentes, sino consecuencia de cómo están conectados los actores (Forrester, 1961; Sterman, 2000).

**En el mapa:** la vista *Estructura* muestra los elementos y sus conexiones. La vista *Ciclos causales* muestra qué comportamiento genera esa estructura.

## Diagramas de ciclos causales (CLD)

Un CLD une **variables** (cosas que pueden subir o bajar) con flechas de **polaridad**:

- `+` : si A sube, B sube (y si A baja, B baja), en relación con lo que pasaría sin el cambio.
- `−` : si A sube, B baja.

Regla práctica (Sterman, 2000, cap. 5): las variables deben ser sustantivos que se puedan medir, como "cómputo disponible para China", y no acciones como "China compra chips".

**En el mapa:** los nodos `v_*` y la lista `causal`.

## Ciclos reforzadores (R) y de balance (B)

- **Reforzador (R):** amplifica el cambio. Crecimiento o colapso exponencial.
- **Balance (B):** contrarresta el cambio y busca un objetivo o un límite.

**La regla del signo:** si un ciclo tiene un número par de enlaces negativos es R, y si es impar es B. `scripts/build.py` lo verifica en cada ciclo. Al construir este mapa, el validador detectó que la primera versión de "Cerrar las fugas" (B2) era en realidad reforzadora, y así nació el ciclo R5, "Gato y ratón". Es un buen ejemplo de para qué sirve formalizar.

## Retrasos

Los retrasos entre causa y efecto generan oscilación y sobrerreacción (Sterman, 2000, cap. 17). Construir una planta de empaquetado tarda años, y por eso la demanda de IA produce ciclos de escasez y luego exceso de capacidad.

**En el mapa:** las flechas con `"delay": true`, como c3, c7 y c13.

## Arquetipos de sistemas

Patrones de estructura que se repiten en dominios muy distintos (Senge, 1990; Kim, 1994):

| Arquetipo | Estructura | Ciclo del mapa |
|---|---|---|
| Límites al crecimiento | Un R choca contra un B | R1 + B1 (demanda de IA vs. CoWoS) |
| Escalada | Dos actores reaccionan a la amenaza del otro | R2, R4, R5 |
| Soluciones que fallan | La solución tiene efectos secundarios que agravan el problema con retraso | R3 |
| Búsqueda de objetivo | Una brecha activa una corrección | B2 |

## Restricciones y cuellos de botella

La **teoría de restricciones** (Goldratt, 1984) dice que el rendimiento de un sistema lo fija su restricción más estrecha. Mejorar cualquier otra cosa no sirve.

**En el mapa:** la restricción K1. La producción de Ascend es `mín(dados de SMIC, pilas de HBM, empaquetado)`. Si HBM es la restricción, más capacidad en SMIC no cambia la producción.

En redes, un **chokepoint** es un nodo por el que pasa mucho flujo y que no es fácil sustituir. Farrell y Newman (2019) muestran cómo los Estados que controlan estos nodos los convierten en poder coercitivo (*weaponized interdependence*). Es exactamente lo que hacen EE. UU. con EUV y HBM, y China con los minerales.

## Puntos de apalancamiento

Meadows (1999) ordena los lugares donde intervenir en un sistema, de menor a mayor impacto: parámetros (cantidades), retrasos, ciclos B, ciclos R, flujos de información, reglas, metas y paradigmas. Ejercicio: clasifica en esa escala cada política del mapa (controles, Big Fund, CHIPS Act, MATCH Act).

## Límites del modelo

"Todos los modelos están equivocados" (Box; Sterman, 2002). Este mapa:
- Agrega actores; por ejemplo, "Equipos de EE. UU. y Japón" esconde diferencias importantes.
- Usa polaridades cualitativas, sin magnitudes.
- Mezcla evidencia de solidez muy distinta. Por eso cada afirmación tiene un nivel de `confidence`.

## Referencias

- Forrester, J. W. (1961). *Industrial Dynamics*. MIT Press.
- Meadows, D. H. (1999). *Leverage Points: Places to Intervene in a System*. Sustainability Institute.
- Meadows, D. H. (2008). *Thinking in Systems: A Primer*. Chelsea Green.
- Senge, P. M. (1990). *The Fifth Discipline*. Doubleday.
- Kim, D. H. (1994). *Systems Archetypes I*. Pegasus Communications.
- Sterman, J. D. (2000). *Business Dynamics: Systems Thinking and Modeling for a Complex World*. McGraw-Hill.
- Sterman, J. D. (2002). All models are wrong: reflections on becoming a systems scientist. *System Dynamics Review*, 18(4).
- Goldratt, E. M. (1984). *The Goal*. North River Press.
- Farrell, H., & Newman, A. L. (2019). Weaponized Interdependence. *International Security*, 44(1), 42–79.
- Miller, C. (2022). *Chip War*. Scribner. (Contexto histórico de la industria.)
