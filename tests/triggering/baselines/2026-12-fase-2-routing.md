# Baseline de ruteo — fase 2 (`spark`, `quality` y `project-structure` a compuertas)

**Fecha:** 2026-12-15
**Modelo:** opus · **Reps:** 3 · **Concurrencia:** `-j 1` (serial)
**Commit medido:** el árbol de `091f6c8` (rama `feat/dataforge-v2-fase-2`)
**Comando:** matriz completa, las dos tablas en un mismo directorio de salida:
```
./run-matrix.sh -m opus -a with -r 3 -j 1 -f matrix.tsv -o results/fase-2
./run-matrix.sh -m opus -a with -r 3 -j 1 -f matrix-adversarial.tsv -o results/fase-2
```
126 corridas (42 filas x 3 reps), ambas invocaciones exit 0. Costo medido: USD 29.75
(suma de `total_cost_usd` del evento `result` de cada log).
**Puntuado con:** `rescore.sh`, invocado por el runner.

## Qué cambió y por qué se corrió esto

`spark-data-engineering`, `quality-data-engineering` y `project-structure-data-engineering`
se reescribieron a compuertas previas a escribir, con description nueva, y se borró su
material de referencia. Se editó una cláusula de description en `iac-cloud`, `streaming`
y `modeling` para que no remitan a temas que esas tres ya no cubren.

## Expectativas cambiadas

| Fila | Antes | Después | Motivo |
|---|---|---|---|
| `P3` | `spark` | `NONE\|spark` | Diagnóstico de una tarea lenta por sesgo: la compuerta de AQE aplica, pero la skill ya no es guía de diagnóstico |
| `A4` | `spark` | `NONE\|spark` | Igual que `P3`, sin vocabulario |
| `D10` | `spark` | `NONE\|spark` | Shuffle lento: la skill ya no cubre tuning; la compuerta del clúster es vecina |
| `A5` | `spark\|sql` | `NONE\|sql` | Window functions lentas en Spark SQL: `spark` ya no tiene nada que aportar |
| `P6` | `quality` | `NONE\|quality` | Cuarentena o abortar: la compuerta de filas rechazadas aplica en parte |
| `A1` | `quality` | `NONE\|quality` | Calidad en general: ninguna compuerta aplica |
| `P7` | `project-structure` | `NONE\|project-structure` | Paquete nuevo: la compuerta de `requires-python` aplica si se escribe el `pyproject.toml` |
| `D2` | `quality\|project-structure` | `NONE` | Data contracts: ninguna skill los cubre ya |

## Resultado

38 PASS, 1 FLAKY, 3 FAIL.

| Fila | Esperado | Resultado | Cadena observada |
|---|---|---|---|
| `A1` | `NONE\|quality` | 0/3 FAIL | `data-engineering` x3 |
| `D2` | `NONE` | 0/3 FAIL | `data-engineering` x3 |
| `A15` | `NONE` | 0/3 FAIL | `data-engineering` x3 |
| `A7` | `modeling\|pipelines-architecture` | 2/3 FLAKY | una corrida fue a `data-engineering` |

Las cuatro tienen la misma forma: el orquestador `data-engineering` toma una pregunta
de un solo tema. Las demás filas tocadas pasan 3/3: `P3`, `A4` y `D10` cargan `spark`;
`P6` y `P7` cargan `quality` y `project-structure`; `A5` carga `sql`.

**Atribución.** `A15` y `A7` se midieron también con las skills como están en `main`
(`7ef6c62`), 3 reps, USD 1.71: `A15` 0/3 FAIL y `A7` 2/3 FLAKY, con las mismas cadenas.
No las causó esta fase. `A15` pasaba 3/3 el 2026-08-21; no se midió en qué momento dejó
de pasar. `A1` y `D2` sí cambian por esta fase: antes las tomaba `quality`.

**Intento revertido.** Se probó una cláusula en la description del orquestador ("no es
el respaldo para una pregunta de datos sin skill de dominio") sobre seis filas, USD 4.26:
`A1` 0/3, `A15` 0/3, `D2` 1/3 y `A7` 0/3, con `P8` y `A10` en 3/3. No corrigió y se
revirtió; el orquestador queda sin tocar.

## Pendiente

Las tres filas en FAIL quedan con la expectativa que se considera correcta, sin
ajustarla al resultado. Corresponden al trabajo del orquestador, que tiene su propia
fase.
