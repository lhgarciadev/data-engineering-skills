# Baseline de ruteo — poda de `python-data-engineering`

**Fecha:** 2026-12-15
**Modelo:** opus · **Reps:** 3 · **Concurrencia:** `-j 1` (serial)
**Commit medido:** `affa77f` (rama `feat/dataforge-v2-fase-1`), más los cambios de matriz de este commit
**Comando:** el runner no acepta una lista de ids en `-c` (un solo id), así que se filtraron
las filas a dos matrices temporales y se corrieron en un mismo directorio de salida:
```
./run-matrix.sh -m opus -a with -r 3 -j 1 -f <subconjunto de matrix.tsv> -o results/python-poda
./run-matrix.sh -m opus -a with -r 3 -j 1 -f <subconjunto de matrix-adversarial.tsv> -o results/python-poda
```
45 corridas contadas en disco antes de puntuar (15 casos x 3 reps); `run-reps` = 3.
Ambas invocaciones exit 0. Costo medido: unos USD 10.6 en total, unos 0.24 por corrida
(10.5915 / 45 = 0.235, suma de `total_cost_usd` del evento `result` de cada log; la
corrida más barata costó 0.17).
**Puntuado con:** `rescore.sh`, invocado por el runner.

## Qué cambió y por qué se corrió esto

`python-data-engineering` se reescribió a cuatro compuertas previas a escribir código de
ingesta (build or buy ante un extractor nuevo, recarga completa o marca de agua por tabla,
la marca de agua sobrevive a la corrida, y sin marca de agua se frena ante un renombre o
movimiento). Se borró su contenido anterior (memoria/generadores, librería de validación,
escrituras idempotentes, escrituras masivas) y se editó una cláusula de description en
`pipelines-architecture`, `project-structure` y `quality`.

## Expectativas ratificadas

| Fila | Antes | Después | Motivo |
|---|---|---|---|
| `P1` | `python-data-engineering` | `NONE` | se borró el contenido de memoria y generadores |
| `D4` | `python-data-engineering` | `NONE` | se borró la guía de elección de librería de validación (después se amplió a `NONE\|quality-data-engineering`, ver la nota del final) |
| `D5` | `python-data-engineering` | `pipelines-architecture-data-engineering` | se borraron las escrituras idempotentes del lado de la task; `pipelines-architecture` cubre la idempotencia |
| `A6` | `python-data-engineering\|sql-data-engineering` | `sql-data-engineering` | se borró el contenido de escrituras masivas |
| `P11` (nueva) | — | `python-data-engineering` | fila nueva: ejerce la compuerta de extractor nuevo (build or buy) |
| `P12` (nueva) | — | `python-data-engineering` | fila nueva: ejerce las compuertas de un job incremental (tabla nueva con la marca de agua compartida) |

## Resultado: 14 PASS, 1 FAIL

| Caso | Esperado | Verdict | Cadena por rep |
|---|---|---|---|
| `P1` | `NONE` | 3/3 PASS | `superpowers:systematic-debugging` x3 (solo process skill) |
| `D4` | `NONE` | **0/3 FAIL** | `quality-data-engineering` x3 |
| `D5` | `pipelines-architecture-data-engineering` | 3/3 PASS | `pipelines-architecture-data-engineering` x3 |
| `A6` | `sql-data-engineering` | 3/3 PASS | `sql-data-engineering` x3 |
| `P11` | `python-data-engineering` | 3/3 PASS | `python-data-engineering` x3 |
| `P12` | `python-data-engineering` | 3/3 PASS | `python-data-engineering` x3 |
| `P5` | `pipelines-architecture-data-engineering` | 3/3 PASS | `pipelines-architecture-data-engineering` x3 |
| `D1` | `pipelines-architecture-data-engineering` | 3/3 PASS | `pipelines-architecture-data-engineering` x3 |
| `P6` | `quality-data-engineering` | 3/3 PASS | `quality-data-engineering` x3 |
| `D2` | `quality-data-engineering\|project-structure-data-engineering` | 3/3 PASS | `quality>project-structure`, `quality`, `quality` |
| `P7` | `project-structure-data-engineering` | 3/3 PASS | `project-structure-data-engineering` x3 |
| `A1` | `quality-data-engineering` | 3/3 PASS | `quality-data-engineering` x3 |
| `A2` | `pipelines-architecture-data-engineering` | 3/3 PASS | `pipelines-architecture-data-engineering` x3 |
| `A7` | `modeling\|pipelines-architecture` | 3/3 PASS | `modeling>pipelines-architecture` x3 |
| `A11` | `NONE\|pipelines-architecture` | 3/3 PASS | `pipelines-architecture-data-engineering` x3 |

## Hallazgos

**`D4` falla y es un resultado, no un error de la fila.** La pregunta (Pydantic o Pandera
para validar un dataframe) la toma `quality-data-engineering` en las 3 reps, en posición 1.
La expectativa `NONE` suponía que, borrada la guía de librería de validación de python, nada
se activaría; en realidad `quality-data-engineering` se activó. Los
logs solo muestran eso; si la description de esa skill debe reclamar el tema de la
elección de librería de validación se deja a la revisión de esa skill. Es un hallazgo
sobre esa skill, no sobre `python-data-engineering`, cuyo contenido sobre ese tema ya no
existe. Al momento de la corrida no se tocó ninguna expectativa ni
description (la expectativa de `D4` se cambió después, ver la nota del final).

**`P1`** pasa: el único skill que se activa es el process skill, ningún skill de dominio.

**`D5` mejora** respecto del 2026-08-21 (2/3 FLAKY con `python` esperado): ahora 3/3
hacia `pipelines-architecture`, que es lo que ya hacía el modelo.

**Vecinos con cláusula editada** (`P5`, `D1`, `P6`, `D2`, `P7`, `A1`, `A2`, `A7`, `A11`):
todos 3/3 PASS, sin regresión. Las dos filas nuevas, que ejercen las compuertas
(extractor nuevo, tabla nueva con marca de agua compartida), activan `python` 3/3 en
posición 1.

**Nota del 2026-12-15 (posterior a la corrida): expectativa de `D4`.** Por decisión del
dueño, la expectativa de `D4` en `matrix.tsv` pasó de `NONE` a
`NONE|quality-data-engineering` (misma forma que `A11` en `matrix-adversarial.tsv`). Se
re-puntuaron los logs guardados de `results/python-poda` con `./rescore.sh
results/python-poda matrix.tsv matrix-adversarial.tsv`: `D4` queda 3/3 PASS, con la cadena
`quality-data-engineering` x3 en posición 1; el resto de filas no cambia. No se volvió a
correr ninguna sonda, y la tabla de arriba conserva el resultado original (0/3 FAIL contra
`NONE`).

## Pasada de cierre

**Fecha:** 2026-12-15 · **Modelo:** opus · **Reps:** 3 · `-j 1`

La description de `python-data-engineering` ganó un disparador ("before adding an HTTP
request to an extractor") para la compuerta de timeout. Se corrieron solo las cuatro filas
cuyo prompt menciona una API, un endpoint o un timeout, con el mismo método de matrices
filtradas, en `results/python-cierre`. Ambas invocaciones exit 0; costo medido USD 2.36
(suma de `total_cost_usd` de los 12 logs).

| Fila | Esperado | Aciertos | Veredicto | Cadenas |
|---|---|---|---|---|
| N2 | NONE | 3/3 | PASS | NONE ×3 |
| P11 | python-data-engineering | 3/3 | PASS | python-data-engineering ×3 |
| A6 | sql-data-engineering | 3/3 | PASS | sql-data-engineering ×3 |
| A11 | NONE\|pipelines-architecture-data-engineering | 3/3 | PASS | pipelines-architecture-data-engineering ×3 (una seguida de superpowers:brainstorming) |

Las otras filas de las matrices no se volvieron a correr.

