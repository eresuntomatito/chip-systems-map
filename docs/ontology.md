# Ontología y formato de datos

Archivo principal: `data/graph.json`. Fuentes: `data/sources.json`. Todo se valida con `python3 scripts/build.py`.

## Nodos

```json
{"id": "cowos", "label": "Empaquetado avanzado (CoWoS)", "type": "technology",
 "region": "TW", "desc": "…", "chokepoint": true,
 "evidence": [{"source": "<id de sources.json>", "claim": "…", "confidence": "high|medium|low"}]}
```

| type | Qué representa | Ejemplos |
|---|---|---|
| `company` | Empresa o grupo de empresas | ASML, TSMC, Huawei |
| `government` | Gobierno o agencia | Commerce/BIS, gobierno neerlandés |
| `technology` | Capacidad técnica o producto intermedio | EUV, HBM, CoWoS |
| `resource` | Recurso natural o material | Galio, germanio |
| `policy` | Ley, regla o programa | Controles, Big Fund III |
| `variable` | Cantidad que sube o baja (solo vista causal) | Cómputo disponible para China |

`chokepoint: true` = pocos proveedores, difícil de sustituir y necesario aguas abajo.

## Relaciones estructurales (`edges`)

| rel | Lectura | Cuenta como flujo |
|---|---|---|
| `supplies` | A provee a B | sí |
| `produces` | A produce B | sí |
| `enables` | A es condición técnica para B | sí |
| `input_to` | A es insumo de B | sí |
| `funds` | A financia a B | sí |
| `designs_for` | A diseña y B fabrica | no |
| `restricts` | A restringe a B | no |
| `enacts` | A emite la política B | no |
| `licenses` | A otorga licencias a B | no |
| `pressures` | A presiona a B | no |

## Enlaces causales (`causal`)

```json
{"id": "c12", "from": "v_control_strength", "to": "v_cn_substitution", "polarity": "+",
 "delay": false, "contested": false, "evidence": [ … ]}
```

- `delay`: el efecto tarda en llegar (meses o años).
- `contested`: hay evidencia en ambos sentidos. La evidencia debe incluir las dos posturas.

## Ciclos (`loops`) y restricciones (`constraints`)

Un ciclo es una lista ordenada de ids causales que debe cerrarse (el `to` de cada enlace es el `from` del siguiente). Su `type` (R/B) debe coincidir con la regla de signos. Una restricción nombra su recurso `binding` y los nodos involucrados.

## Reglas del validador

1. Todos los ids referenciados existen.
2. Toda arista estructural y causal tiene al menos una evidencia.
3. Toda evidencia apunta a una fuente registrada, con confianza válida.
4. Cada ciclo se cierra y su tipo coincide con la paridad de sus enlaces negativos.

## Cómo agregar algo

1. Registra la fuente en `sources.json` (id en minúsculas con guiones, incluyendo año).
2. Guarda su PDF como `sources/pdf/<id>.pdf`.
3. Agrega el nodo o arista con su `evidence`.
4. Corre `python3 scripts/build.py` y abre `viz/index.html`.
