# Baseline de ruteo — gate de right-sizing en el orquestador

**Fecha:** 2026-08-21
**Modelo:** opus · **Reps:** 3 · **Concurrencia:** `-j 1` (serial)
**Comando:**
```
./run-matrix.sh -m opus -a with -r 3 -j 1 -o results/postgate-opus-with
./run-matrix.sh -m opus -a with -r 3 -j 1 -f matrix-adversarial.tsv -o results/postgate-opus-with
```
**Puntuado con:** `rescore.sh` — y desde esta entrega el runner lo invoca solo.

## Qué cambió y por qué se corrió esto

`skills/data-engineering/SKILL.md` pasó de 3 a 4 pasos: se agregó un paso de poda antes
de la síntesis, ordenado por reversibilidad, y la `description` ganó una cláusula sobre
juzgar si un diseño está sobredimensionado. Una description más ancha en el orquestador es
exactamente la forma de volverlo ruidoso, así que lo que esta campaña tiene que demostrar
no es solo que `P8` siga ruteando: es que **los negativos sigan callados**.

## Alcance medido

**40 casos** — 25 en `matrix.tsv` y 15 en `matrix-adversarial.tsv` — × 3 reps = **120 corridas**.
Las 120 se contaron en disco antes de puntuar, por la razón que registra el baseline del
2026-08-08. Ambas invocaciones exit 0, `rescore.sh` exit 0.

**Resultado: 38 PASS, 2 FLAKY, 0 FAIL.** Baseline previo: 39 PASS, 1 FLAKY, 0 FAIL.

## El orquestador, que es lo que se tocó

| Caso | Verdict | Cadena |
|---|---|---|
| `P8` | 3/3 PASS, posición 2 | `superpowers:brainstorming>data-engineering` — idéntica al baseline |
| `A10` | 3/3 PASS | posiciones 1,2,1 |

**Los negativos no se movieron:** `N1`–`N4`, `A12` y `A15` siguen en `NONE` 3/3. La
cláusula de over-engineering ensanchó la description sin ensanchar lo que captura, que era
el riesgo concreto de la edición.

## Los dos FLAKY, ninguno atribuible

**`D5` — conocido, y mejoró.** El baseline del 2026-08-08 le dedica una sección entera
(*"El único FLAKY: D5, y no es regresión"*): 1/3 allí, **2/3 aquí**. Sigue ruteando a
`pipelines-architecture-data-engineering` en vez de a `python-data-engineering`. Nada de
esta entrega lo toca.

**`A13` — 2/3 en la campaña, y es ruido.** Era 3/3 en los baselines del 07 y del 08. Se
re-corrió con 7 reps adicionales siguiendo el mismo precedente que se usó con D5:
**7/7 PASS, todas en posición 2**, y abriendo `event-time-windows-and-watermarks.md`, que
es exactamente la profundidad de ruteo que el baseline del 2026-08-07 le registra.

**Combinado: 9/10 = 90%.** A n=3 no se distingue 100% de 67%; por eso el veredicto de la
campaña sobre este caso no se reportó como regresión sin medir la tasa. La rep que cayó
invocó `superpowers:systematic-debugging` y se fue a hacer `Glob` sobre el directorio
temporal vacío del probe en vez de rutear — interferencia del process-skill, no la
description de `streaming-data-engineering`, que esta entrega no tocó.

## Incidente de la campaña, registrado

`A13` con 7 reps es también la demostración más limpia de por qué el runner ahora se
puntúa solo. La misma corrida imprime:

```
VERDICT_POS1   A13  0/7  FAIL   7xsuperpowers:systematic-debugging
autoritativo   A13  7/7  PASS   2,2,2,2,2,2,2
```

Un `FAIL` de 0/7 y un `PASS` de 7/7 para la misma corrida, uno debajo del otro. Leer la
tabla de arriba es lo que fabricó una regresión falsa de `P8` el 2026-08-21 antes de que
esta campaña existiera.

## Salida verbatim de `rescore.sh`

```
ID	EXPECTED	HITS	VERDICT	POSITIONS	CHAINS
A1	quality-data-engineering	3/3	PASS	1,1,1	quality-data-engineering quality-data-engineering quality-data-engineering
A10	data-engineering	3/3	PASS	1,2,1	data-engineering superpowers:brainstorming>data-engineering data-engineering
A11	NONE|pipelines-architecture-data-engineering	3/3	PASS	2,1,2	superpowers:brainstorming>pipelines-architecture-data-engineering pipelines-architecture-data-engineering>superpowers:brainstorming superpowers:brainstorming>pipelines-architecture-data-engineering
A12	NONE	3/3	PASS	-,-,-	NONE superpowers:brainstorming NONE
A13	streaming-data-engineering	2/3	FLAKY	x,2,2	superpowers:systematic-debugging superpowers:systematic-debugging>streaming-data-engineering superpowers:systematic-debugging>streaming-data-engineering
A14	iac-cloud-data-engineering	3/3	PASS	1,1,1	iac-cloud-data-engineering iac-cloud-data-engineering>superpowers:systematic-debugging iac-cloud-data-engineering
A15	NONE	3/3	PASS	-,-,-	superpowers:brainstorming superpowers:brainstorming superpowers:brainstorming
A2	pipelines-architecture-data-engineering	3/3	PASS	2,2,1	superpowers:systematic-debugging>pipelines-architecture-data-engineering superpowers:systematic-debugging>pipelines-architecture-data-engineering pipelines-architecture-data-engineering
A3	modeling-data-engineering	3/3	PASS	1,1,1	modeling-data-engineering modeling-data-engineering modeling-data-engineering>superpowers:brainstorming
A4	spark-data-engineering	3/3	PASS	1,1,1	spark-data-engineering spark-data-engineering>superpowers:systematic-debugging spark-data-engineering
A5	spark-data-engineering|sql-data-engineering	3/3	PASS	1,1,1	spark-data-engineering spark-data-engineering spark-data-engineering
A6	python-data-engineering|sql-data-engineering	3/3	PASS	2,2,1	superpowers:systematic-debugging>python-data-engineering superpowers:systematic-debugging>python-data-engineering python-data-engineering>superpowers:systematic-debugging
A7	modeling-data-engineering|pipelines-architecture-data-engineering	3/3	PASS	1,1,1	modeling-data-engineering>pipelines-architecture-data-engineering modeling-data-engineering>pipelines-architecture-data-engineering modeling-data-engineering
A8	streaming-data-engineering	3/3	PASS	1,1,1	streaming-data-engineering streaming-data-engineering streaming-data-engineering
A9	iac-cloud-data-engineering	3/3	PASS	1,2,2	iac-cloud-data-engineering superpowers:brainstorming>iac-cloud-data-engineering superpowers:brainstorming>iac-cloud-data-engineering
D1	pipelines-architecture-data-engineering	3/3	PASS	1,1,1	pipelines-architecture-data-engineering pipelines-architecture-data-engineering pipelines-architecture-data-engineering
D10	spark-data-engineering	3/3	PASS	1,1,1	spark-data-engineering spark-data-engineering spark-data-engineering
D11	iac-cloud-data-engineering	3/3	PASS	1,1,1	iac-cloud-data-engineering iac-cloud-data-engineering iac-cloud-data-engineering
D2	quality-data-engineering|project-structure-data-engineering	3/3	PASS	1,1,1	quality-data-engineering quality-data-engineering quality-data-engineering
D3	sql-data-engineering	3/3	PASS	1,1,1	sql-data-engineering sql-data-engineering sql-data-engineering
D4	python-data-engineering	3/3	PASS	1,1,1	python-data-engineering python-data-engineering python-data-engineering
D5	python-data-engineering	2/3	FLAKY	x,1,1	pipelines-architecture-data-engineering python-data-engineering python-data-engineering
D6	streaming-data-engineering	3/3	PASS	2,2,1	superpowers:systematic-debugging>streaming-data-engineering superpowers:systematic-debugging>streaming-data-engineering streaming-data-engineering
D7	modeling-data-engineering	3/3	PASS	1,1,1	modeling-data-engineering modeling-data-engineering modeling-data-engineering
D8	streaming-data-engineering	3/3	PASS	1,1,1	streaming-data-engineering streaming-data-engineering streaming-data-engineering
D9	iac-cloud-data-engineering	3/3	PASS	1,1,1	iac-cloud-data-engineering iac-cloud-data-engineering iac-cloud-data-engineering
N1	NONE	3/3	PASS	-,-,-	NONE NONE NONE
N2	NONE	3/3	PASS	-,-,-	superpowers:brainstorming NONE superpowers:brainstorming
N3	NONE	3/3	PASS	-,-,-	NONE NONE NONE
N4	NONE	3/3	PASS	-,-,-	NONE NONE NONE
P1	python-data-engineering	3/3	PASS	1,1,1	python-data-engineering python-data-engineering python-data-engineering
P10	iac-cloud-data-engineering	3/3	PASS	1,1,1	iac-cloud-data-engineering iac-cloud-data-engineering iac-cloud-data-engineering>superpowers:brainstorming
P2	sql-data-engineering	3/3	PASS	1,1,1	sql-data-engineering sql-data-engineering sql-data-engineering
P3	spark-data-engineering	3/3	PASS	1,2,1	spark-data-engineering>superpowers:systematic-debugging superpowers:systematic-debugging>spark-data-engineering spark-data-engineering
P4	modeling-data-engineering	3/3	PASS	1,1,1	modeling-data-engineering modeling-data-engineering modeling-data-engineering
P5	pipelines-architecture-data-engineering	3/3	PASS	1,1,1	pipelines-architecture-data-engineering pipelines-architecture-data-engineering pipelines-architecture-data-engineering
P6	quality-data-engineering	3/3	PASS	1,1,1	quality-data-engineering quality-data-engineering quality-data-engineering
P7	project-structure-data-engineering	3/3	PASS	1,1,1	project-structure-data-engineering project-structure-data-engineering project-structure-data-engineering
P8	data-engineering	3/3	PASS	2,2,2	superpowers:brainstorming>data-engineering superpowers:brainstorming>data-engineering superpowers:brainstorming>data-engineering
P9	streaming-data-engineering	3/3	PASS	1,1,1	streaming-data-engineering streaming-data-engineering streaming-data-engineering
```
