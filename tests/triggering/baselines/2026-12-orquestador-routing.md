# Baseline de ruteo — descripción del orquestador `data-engineering`

**Fecha:** 2026-12-15
**Modelo:** opus · **Reps:** 3 · **Concurrencia:** `-j 1` (serial)
**Punto de partida:** `d2a0592` (`main` tras la fase 2), donde `A1`, `D2` y `A15` fallan y `A7` es inestable
porque el orquestador toma preguntas de un solo tema (`2026-12-fase-2-routing.md`).
**Comando**, sobre subconjuntos de las dos matrices:
```
./run-matrix.sh -m opus -a with -r 3 -j 1 -f <filas> -o results/router-v1
./run-matrix.sh -m opus -a with -r 3 -j 1 -f <filas> -o results/router-v2
```
56 corridas. Costo medido: USD 12.65 (suma de `total_cost_usd`), contra un tope de USD 15.
**Puntuado con:** `rescore.sh`, invocado por el runner. No se cambió ninguna expectativa.

## Qué cambió

Solo la description de `skills/data-engineering/SKILL.md`. La decisión del responsable fue que
el orquestador es la entrada del trabajo que cruza varios dominios, no el respaldo de cualquier
pregunta de datos sin skill propia.

- Sale la lista con los nombres de las nueve skills. Funcionaba como índice temático: ante una
  pregunta de calidad, el modelo entraba por el orquestador para llegar a `quality`.
- El caso de un solo tema se dice en positivo: va a la skill de ese dominio o no necesita skill.
- De 957 a 496 caracteres (tope propio: 500).

## Resultado

| Fila | Esperado | `main` | Texto 1 (524 car.) | Texto final (496 car.) |
|---|---|---|---|---|
| `D2` | `NONE` | 0/3 FAIL | 3/3 PASS | 3/3 PASS |
| `A7` | `modeling\|pipelines-architecture` | 2/3 FLAKY | 3/3 PASS | 3/3 PASS |
| `P8` | `data-engineering` | 3/3 PASS | 3/3 PASS | 3/3 PASS |
| `A10` | `data-engineering` | 3/3 PASS | 3/3 PASS | 3/3 PASS |
| `A1` | `NONE\|quality` | 0/3 FAIL | 2/3 FLAKY | 0/3 FAIL |
| `A15` | `NONE` | 0/3 FAIL | 1/3 FLAKY | 0/3 FAIL |

El texto final es el texto 1 sin la cláusula «for its stated requirements», que se quitó para
cumplir el tope. Con tres repeticiones, la diferencia entre los dos textos en `A1` y `A15` no
se distingue del ruido; lo que sí se repite en las dos mediciones es `D2` y `A7` corregidas y
`P8` y `A10` intactas.

**Comillas.** La description lleva dos puntos («one system: designing»), y sin comillas eso no
es YAML válido: Claude Code lo cargó igual en las 54 corridas, pero un parser estricto lo
rechaza. Quedó entre comillas dobles, que no cambia el valor leído. Con el encabezado ya entre
comillas se repitieron `P8` y `D2`, una corrida cada una: `P8` carga el orquestador y `D2` queda
en `NONE`. La compuerta 7 de `tests/gates/pre-commit-gates.sh` detecta ese defecto desde ahora.

**Filas vecinas**, medidas con el texto 1 (no se repitieron con el final): `P1`, `D4`, `D11`,
`A5`, `A11` y `A12` pasan 3/3. Ninguna se desvió al orquestador.

## Pendiente

- `A1` (los números del reporte no cuadran con el origen) y `A15` (montar un feature store)
  siguen yendo al orquestador. Tres redacciones no lo corrigieron: el modelo busca la skill
  cuyo nombre se parece más a «datos». La alternativa que queda es renombrar el orquestador,
  que cambia identificadores instalados y la decide el responsable.
- `A15` espera `NONE` desde agosto, cuando la suite excluía el aprendizaje automático. Montar
  un feature store es un diseño de varios componentes, que es el territorio declarado del
  orquestador; si esa lectura se acepta, la expectativa pasaría a `NONE|data-engineering`.
  No se cambió.

## Un intento anterior

En la fase 2 se probó añadir una cláusula negativa a la description vieja («no es el respaldo
para una pregunta de datos sin skill de dominio»). No corrigió y se revirtió; está en
`2026-12-fase-2-routing.md`.
