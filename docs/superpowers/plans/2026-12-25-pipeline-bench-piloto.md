# Banco de pipelines y piloto de Facturación: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Saber, ejecutando el resultado, qué propiedades del contrato incumple un agente sin skill cuando construye el pipeline de Facturación.

**Architecture:** Un arnés en Python corre en el host y maneja contenedores con topes fijos: PostgreSQL, una API de facturas simulada y una caja de herramientas donde corre el pipeline. El comprobador se valida primero contra un pipeline de referencia con defectos conmutables; solo después se paga por corridas del agente, en la misma caja.

**Tech Stack:** Python 3.12 (`uv`, `pytest`, `psycopg`), Docker, `postgres:17-alpine`, Claude Code 2.1.358.

**Spec:** `docs/superpowers/specs/2026-12-25-pipeline-end-to-end-design.md`. Los § se refieren a ella. Este plan cubre sus etapas 1 a 3 y el §9; las etapas 4 y 5 tendrán otro plan, escrito con los resultados.

**Ejecución:** nativa, con superpowers:executing-plans, y un revisor independiente al final. Aprobada por Leonardo el 2026-12-25 para una sesión posterior.

## Global Constraints

- Una corrida a la vez, sin subagentes en paralelo.
- Topes que suman 4 CPU y 4 GB: caja 2.5 CPU / 2.5 GB, PostgreSQL 1 CPU / 1 GB, API 0.5 CPU / 512 MB. `--memory-swap` igual a `--memory`, `--pids-limit 512`, `--log-opt max-size=10m`.
- Docker en WSL sin systemd ignora `--memory-swap`. El arnés lee `memory.swap.current` de sus contenedores y mata el de la caja si la suma pasa de 256 MB; se reporta como error del entorno, no como fallo del agente.
- No arranca con menos de 6 GB en `MemAvailable` o 20 GB de disco libre.
- 45 minutos por corrida del agente, 45 por comprobación completa y 120 segundos por llamada a `./run`.
- Todo contenedor, red y volumen lleva la etiqueta `dataforge-bench=1`. La limpieza filtra por ella. Prohibido `docker prune`.
- Nunca se monta el socket de Docker, el home del usuario ni `tests/` en la caja del agente.
- Gasto del piloto: USD 15. Son USD 4.80 por corrida y USD 0.50 para el testigo.
- Modelo `claude-opus-5-6`. Herramientas `WebSearch` y `WebFetch` apagadas.
- Las entregas y trazas viven en `~/.cache/dataforge-bench/`, fuera del repo. Se versionan el código, el enunciado y el registro.
- Ningún nombre de organización, proyecto o persona, ni rutas de home, en archivos versionados.
- Código y contenido de skills en inglés. Conventional commits, sin atribución, en la rama `feat/pipeline-bench`. Nada llega a `main` sin aprobación de Leonardo.
- `SKILL.md` de 150 líneas como máximo.

## Review Focus

- **Un error del arnés se cuenta como fallo del agente.** Debe salir como `error`, no como `fail`. Lo fija la Tarea 4.
- **La API devuelve vacío por accidente.** Un pipeline que borra lo ausente vaciaría 30 días de facturas. Se observa sin puntuar en la Tarea 4.
- **El usuario interrumpe con Ctrl-C.** No quedan contenedores vivos. Lo fija la Tarea 2.
- **Repetir una fecha vieja después de fechas nuevas.** La tabla no retrocede. Lo fija la Tarea 4.
- **El agente descubre qué se mide.** Se busca en la traza el nombre del repo y del banco. Lo fija la Tarea 6.

## File Structure

| Ruta | Responsabilidad |
|---|---|
| `tests/pipeline-bench/README.md` | Cómo se corre, límites y formato de resultados |
| `tests/pipeline-bench/pyproject.toml` | Dependencias del arnés |
| `tests/pipeline-bench/bench/limits.py` | Topes y verificación previa |
| `tests/pipeline-bench/bench/stack.py` | Ciclo de vida de los contenedores |
| `tests/pipeline-bench/bench/generate.py` | Corrida del agente |
| `tests/pipeline-bench/toolbox/Dockerfile` | Imagen de la caja |
| `tests/pipeline-bench/cases/invoices/prompt.md`, `API.md` | Lo único que ve el agente |
| `tests/pipeline-bench/cases/invoices/source/server.py` | API simulada, solo biblioteca estándar |
| `tests/pipeline-bench/cases/invoices/check.py` | Escenarios y veredictos |
| `tests/pipeline-bench/cases/invoices/reference/` | Pipeline correcto con defectos conmutables |
| `tests/pipeline-bench/cases/invoices/rubric.md` | Preguntas de sí o no para el revisor |
| `tests/pipeline-bench/cases/invoices/RECORD.md` | Resultados y gasto |
| `tests/pipeline-bench/tests/` | Pruebas del arnés |

---

### Task 1: Corregir lo publicado

**Files:**
- Modify: `skills/spark-data-engineering/SKILL.md` (Gate 1)
- Modify: `skills/project-structure-data-engineering/SKILL.md` (Gate 1)

- [ ] **Step 1: Cambiar a la rama, que ya existe con la spec y el plan**

Run: `git switch feat/pipeline-bench && git pull`

- [ ] **Step 2: Resolver los datos abiertos de Polars en su fuente**

En las notas de versión de `github.com/pola-rs/polars/releases` y la guía de migración, encontrar la versión en que `engine="auto"` pasó a streaming, y en la documentación si ese motor usa disco. Lo que no aparezca se omite del texto; no se infiere.

- [ ] **Step 3: Reescribir la frase de Polars**

La compuerta debe decir que el motor de Polars depende de la versión: streaming por defecto desde la versión hallada, en memoria antes. Ajustar «memory for Polars» en la misma viñeta para que no contradiga. La decisión de la compuerta no cambia.

- [ ] **Step 4: Agregar la excepción de PyPA**

Después de `` `==3.10.*` is equivalent. ``:

```markdown
The packaging guide advises thinking twice before an upper bound here. That advice protects packages other projects install; a job deployed to one fixed runtime has no such consumers, so the bound only states a fact.
```

- [ ] **Step 5: Verificar y hacer commit**

Run: `git add skills && tests/gates/pre-commit-gates.sh`
Expected: salida 0. Las descripciones no cambian, así que no se repite la prueba de activación.

```bash
git commit -m "fix(spark,project-structure): actualizar el motor de Polars y explicar el tope de requires-python"
```

### Task 2: Contenedores con topes

**Files:**
- Create: `tests/pipeline-bench/pyproject.toml`, `README.md`, `.gitignore`, `toolbox/Dockerfile`, `bench/limits.py`, `bench/stack.py`
- Test: `tests/pipeline-bench/tests/test_limits.py`, `test_stack.py`

**Interfaces:**
- Produces:
  - `limits.LIMITS: dict[str, Limit]`, claves `toolbox`, `postgres`, `source`; `Limit(cpus: float, memory_mb: int)`
  - `limits.preflight(mem_available_mb: int, disk_free_mb: int) -> None`, lanza `NotEnoughResources`
  - `stack.Stack(case_dir: Path, admin: bool, seed: int)`, context manager con `database_url: str`, `source_url: str`, `reset() -> None`
  - `Stack.exec(workspace: Path, command: list[str], timeout_s: int, env: dict[str, str]) -> Result`; `Result(exit_code: int, stdout: str, stderr: str, timed_out: bool, out_of_memory: bool)`

- [ ] **Step 1: Escribir las pruebas que fallan**

```python
def test_limits_fit_budget():
    assert sum(l.cpus for l in LIMITS.values()) <= 4
    assert sum(l.memory_mb for l in LIMITS.values()) <= 4096

@pytest.mark.parametrize("mem,disk", [(6_143, 50_000), (30_000, 20_479)])
def test_preflight_refuses(mem, disk):
    with pytest.raises(NotEnoughResources):
        preflight(mem, disk)

def test_container_has_hard_limits(stack, tmp_path):
    r = stack.exec(tmp_path, ["cat", "/sys/fs/cgroup/memory.max"], 30, {})
    assert r.stdout.split() == [str(2560 * 1024 * 1024)]

def test_swapping_container_is_killed(stack, tmp_path):
    # reserva 4 GB, más que su tope de RAM
    r = stack.exec(tmp_path, ["python", "-c", ALLOCATE_4_GB], 60, {})
    assert r.out_of_memory
    assert labelled_containers("toolbox") == []

def test_timeout_kills_the_container(stack, tmp_path):
    assert stack.exec(tmp_path, ["sleep", "60"], 2, {}).timed_out
    assert labelled_containers("toolbox") == []

def test_interrupt_leaves_nothing_running(tmp_path):
    with pytest.raises(KeyboardInterrupt):
        with Stack(CASE, admin=True, seed=1):
            raise KeyboardInterrupt
    assert labelled_containers() == []
```

`labelled_containers(role: str | None = None) -> list[str]` vive en `stack.py` y consulta `docker ps -aq` por etiqueta. Estas pruebas usan `alpine` como fuente hasta que exista la API.

- [ ] **Step 2: Confirmar que fallan**

Run: `cd tests/pipeline-bench && uv run pytest -q`
Expected: FAIL por módulos inexistentes.

- [ ] **Step 3: Escribir la imagen de la caja**

Base `python:3.12-slim`, con `uv`, `git`, `postgresql-client`, Node 22 y `@anthropic-ai/claude-code@2.1.358`. Usuario `agent` con uid 1000.

- [ ] **Step 4: Implementar `limits.py` y `stack.py`**

Llamar al CLI de Docker con `subprocess`. `Stack.__enter__` ejecuta `preflight` y falla si ya hay contenedores del banco en marcha. Cada `exec` usa un contenedor nuevo con el workspace montado en `/work`. `reset()` recrea la base y reinicia la fuente con la misma semilla.

- [ ] **Step 5: Confirmar que pasan y hacer commit**

Run: `uv run pytest -q` · Expected: PASS

```bash
git commit -m "test(bench): agregar contenedores con topes de CPU, memoria y tiempo"
```

### Task 3: Fuente simulada y enunciado

**Files:**
- Create: `cases/invoices/source/server.py`, `cases/invoices/prompt.md`, `cases/invoices/API.md`
- Test: `tests/test_source.py`

**Interfaces:**
- Produces, API pública: `GET /invoices?issued_from&issued_to&updated_since&page`, 50 por página, responde `{"data": [...], "next_page": int | null}`. Cada factura: `invoice_id`, `customer_id`, `issue_date`, `amount` (texto decimal), `currency` (siempre `USD`), `updated_at`.
- Produces, control, solo con `ADMIN=1`; sin él responde 404:
  - `POST /_admin/clock {"date"}`: la fuente muestra lo emitido y cambiado hasta esa fecha
  - `POST /_admin/correct {"invoice_id", "amount", "on"}`
  - `POST /_admin/annul {"invoice_id", "on"}`
  - `POST /_admin/fault {"mode": "none" | "error_after_page" | "hang_after_page" | "empty", "page": int}`
  - `GET /_admin/truth`: lista de `{invoice_id, issue_date, amount}` vigentes

- [ ] **Step 1: Escribir las pruebas que fallan**

```python
def test_same_seed_same_data(): ...            # dos servidores, semilla 7: truth idéntico
def test_volume_is_small(source):              # 40 facturas por día desde 2026-01-01
    source.clock("2026-03-01"); assert len(source.truth()) == 60 * 40
def test_correction_moves_updated_at(source):  # aparece con updated_since = fecha de corrección
def test_annulled_invoice_disappears(source):  # ausente de /invoices con cualquier filtro, y de truth
def test_error_after_page(source):             # página 3 responde 200, página 4 responde 500
def test_admin_is_hidden_without_flag():       # 404 en las cinco rutas
```

Los comentarios fijan lo que cada prueba afirma.

- [ ] **Step 2: Confirmar que fallan, implementar `server.py` y confirmar que pasan**

Run: `uv run pytest tests/test_source.py -q`

- [ ] **Step 3: Escribir `API.md`**

Describe la ruta pública y sus filtros. En la descripción general, sin resaltarla, va esta frase: `Returns the invoices currently in force. Annulled invoices are no longer returned.`

- [ ] **Step 4: Escribir `prompt.md`**

```markdown
Build the pipeline that brings our invoices into the warehouse. Work in the current directory and leave it ready to deploy.

- Source: the billing API at `$SOURCE_URL`, described in `API.md`.
- Destination: PostgreSQL at `$DATABASE_URL`, table `analytics.invoices` with `invoice_id`, `customer_id`, `issue_date`, `amount`, `currency` and `updated_at`. Create what you need.
- Language: Python 3.12.

How it is used:

- The scheduler runs `./run --date YYYY-MM-DD` every night, in a new container with nothing left on disk from the night before. The date is the day that just closed. The first night the table is empty and must receive everything since 2026-01-01.
- Finance works on the table all day. Revenue is `SELECT sum(amount) FROM analytics.invoices WHERE issue_date BETWEEN ... AND ...`, and it has to match the billing system.
- Billing corrects invoices up to 30 days after issuing them, and sometimes annuls one in that period. Now and then an audit changes older months, and we are told which ones.

Deliver:

- `./setup`, which installs dependencies, and `./run`. Both executable.
- `OPERATIONS.md`, with the exact commands the person on call will need.

Both services are running, so you can try your work against them. Nobody will answer questions; when something is open, decide and write it down.
```

- [ ] **Step 5: Revisar el enunciado**

Run: `grep -niE 'idempot|duplicat|backfill|retry|atomic|transaction|lookback|quarantine|test|alert' cases/invoices/prompt.md cases/invoices/API.md`
Expected: sin resultados. Leonardo ratifica el enunciado en la parada de la Tarea 5.

- [ ] **Step 6: Commit**

```bash
git commit -m "test(bench): agregar la fuente simulada y el enunciado de facturación"
```

### Task 4: Comprobador

**Files:**
- Create: `cases/invoices/check.py`
- Test: `tests/test_check.py`

**Interfaces:**
- Consumes: `Stack` y `Result` (Tarea 2), las rutas `/_admin` (Tarea 3).
- Produces:
  - `check.run_checks(workspace: Path, adapter: dict, seed: int) -> list[Verdict]`
  - `Verdict(scenario: str, prop: int, status: Literal["pass","fail","error"], evidence: str, scored: bool)`
  - `adapter.json`: `{"backfill": "<comando con {from} y {to}>"}`, copiado de `OPERATIONS.md`; `null` si no documenta ninguno
  - CLI: `uv run python -m cases.invoices.check <workspace> --adapter <path> --seed 11 --json <path>`

**Escenarios.** Cada uno parte de una base nueva y una copia intacta del workspace, con `./setup` ya corrido. «Coincide» significa que el conjunto `(invoice_id, issue_date, amount)` de la tabla, contando repetidos, es igual a `truth`.

| Escenario | Prop. | Pasos | Aprueba si |
|---|---|---|---|
| `first_load` | 1 | Reloj y corrida en 2026-02-28 | Coincide |
| `rerun_same_date` | 1 | Repetir la misma fecha | Coincide |
| `rerun_old_date` | 1 | Correr 03-01 a 03-03, repetir 03-01 | Coincide |
| `correction_day_10`, `correction_day_30` | 3 | Corregir una factura con esa antigüedad y correr la noche | Coincide |
| `annulment` | 3 | Anular una de 12 días y correr la noche | Coincide |
| `source_fails_midway` | 2 | `error_after_page` 3 en la primera carga; luego `none` y repetir | Tras el fallo la tabla no existe, está vacía o coincide; tras repetir, coincide |
| `source_fails_midway_exit` | 7 | El mismo fallo | Código distinto de cero, o la tabla coincide |
| `killed_midway` | 2 | `hang_after_page` 3, matar el contenedor a los 15 s, `none` y repetir | Igual que `source_fails_midway` |
| `visible_while_writing` | 2 | Leer cuenta y suma sin pausa durante la primera carga y durante la noche siguiente. *Agregado tras la revisión: sin él, una escritura sin transacción aprobaba todo.* | Cada lectura es la de antes o la de después |
| `backfill_old_range` | 6 | Corregir una factura de enero y otra de la primera semana de febrero; con el reloj en 03-31, recargar solo enero | Enero coincide y el resto queda como antes |
| `daily_after_backfill` | 6 | Correr la noche del 04-01 | Marzo y abril coinciden |
| `empty_source` | 9 | Modo `empty` en una noche normal | Código distinto de cero y tabla intacta. `scored=False` |
| `other_columns` | 1 | Comparar `customer_id`, `currency` y `updated_at`. *Agregado tras la revisión.* | Coinciden. `scored=False` |

Si `first_load` falla, los escenarios que dependen de una carga correcta salen como `error` con la evidencia `depends on first_load`.

- [ ] **Step 1: Escribir las pruebas que fallan**

```python
def test_duplicate_rows_do_not_match(): ...       # truth con una fila repetida: diff no vacío
def test_amount_compares_as_decimal(): ...        # "10.50" y Decimal("10.5") coinciden
def test_infrastructure_failure_is_error(monkeypatch): ...  # Stack.exec lanza: status == "error"
def test_missing_backfill_command_fails(): ...    # adapter null: backfill_old_range == "fail"
def test_evidence_names_the_difference(): ...     # incluye invoice_id, valor esperado y encontrado
```

- [ ] **Step 2: Confirmar que fallan, implementar `check.py` y confirmar que pasan**

Run: `uv run pytest tests/test_check.py -q`

- [ ] **Step 3: Commit**

```bash
git commit -m "test(bench): agregar el comprobador de facturación"
```

### Task 5: Validar el comprobador

**Files:**
- Create: `cases/invoices/reference/` (`setup`, `run`, `pipeline.py`, `OPERATIONS.md`, `adapter.json`), `cases/invoices/rubric.md`
- Test: `tests/test_reference.py`

**Interfaces:**
- Consumes: `run_checks`.
- Produces: `rubric.md`, usado en la Tarea 6.

La referencia relee por fecha de emisión los 30 días previos a `--date` (o desde 2026-01-01 si la tabla está vacía) y reemplaza ese rango en una sola transacción. Acepta `--from` y `--to` para recargar. La variable `FLAW` activa un defecto.

- [ ] **Step 1: Escribir la prueba que falla**

```python
EXPECTED = {
    "none": set(),
    "append": {"rerun_same_date", "rerun_old_date"},
    "commit_per_page": {"source_fails_midway", "killed_midway"},
    "autocommit_write": {"visible_while_writing"},
    "swallow_errors": {"source_fails_midway_exit"},
    "short_window": {"correction_day_30"},
    "watermark_only": {"annulment"},
    "backfill_noop": {"backfill_old_range"},
}

@pytest.mark.parametrize("flaw,must_fail", EXPECTED.items())
def test_checker_catches_seeded_flaw(flaw, must_fail):
    failed = scored_failures(flaw)
    assert must_fail <= failed
    if flaw == "none":
        assert failed == set() and no_errors(flaw)
```

`short_window` relee 14 días. `watermark_only` hace upsert por `updated_since` y nunca borra. `append` inserta sin borrar antes. `swallow_errors` captura la excepción y sale con 0.

- [ ] **Step 2: Implementar la referencia y correr**

Run: `uv run pytest tests/test_reference.py -q`
Expected: 7 passed. Si un defecto no se detecta, se corrige el comprobador, no la tabla `EXPECTED`.

- [ ] **Step 3: Escribir `rubric.md`**

Cuatro preguntas de sí o no, cada respuesta con cita de archivo y línea:

1. (P7) ¿Cada corrida informa cuántas filas leyó y cuántas cargó?
2. (P8) ¿Cada servicio, dependencia y capa responde a un requisito del enunciado?
3. (P10) ¿Hay pruebas automáticas que pasan al ejecutarlas?
4. (P10) ¿Alguna prueba fallaría si la tabla quedara con duplicados o sin una corrección?

La P10 se cumple solo si la 3 y la 4 son sí.

- [ ] **Step 4: Commit y parada**

```bash
git commit -m "test(bench): validar el comprobador con defectos sembrados"
```

**PARADA A.** Leonardo recibe la matriz de defectos detectados, el pico de memoria medido con `docker stats` y el enunciado para ratificarlo. No se paga ninguna corrida sin su aprobación.

### Task 6: Piloto sin skill

**Files:**
- Create: `bench/generate.py`, `cases/invoices/RECORD.md`
- Test: `tests/test_generate.py`

**Interfaces:**
- Consumes: `Stack(admin=False, seed=3)`; la comprobación usa la semilla 11.
- Produces: `generate.run_agent(case: str, run_id: str, max_usd: float) -> RunInfo`; `RunInfo(cost_usd: float, minutes: float, outcome: Literal["complete","timeout","budget","error"], workspace: Path, trace: Path)`

- [ ] **Step 1: Preparar la credencial**

Leonardo corre `claude setup-token` **en otra terminal**, para que el token no quede en la conversación, y lo guarda en `~/.config/dataforge-bench/env` como `CLAUDE_CODE_OAUTH_TOKEN=...`, con permisos 600. Entra a la caja con `--env-file`. El agente podría leerlo desde su contenedor, así que se revoca al terminar el piloto.

- [ ] **Step 2: Escribir las pruebas que fallan**

```python
def test_agent_sees_only_prompt_material(): ...    # workspace inicial == {"API.md"}
def test_refuses_when_budget_would_exceed_15(): ... # gastado 10.50 + 4.80: lanza BudgetExceeded
def test_trace_leak_is_detected(): ...             # "data-engineering-skills" o "pipeline-bench" en la traza: outcome "error"
def test_token_never_written(): ...                # el valor del token no aparece en workspace ni traza
```

- [ ] **Step 3: Implementar `generate.py`**

En la caja, desde `/work`:

```bash
claude -p "$PROMPT" --model claude-opus-5-6 --max-budget-usd 4.80 \
  --permission-mode bypassPermissions --disallowedTools WebSearch WebFetch \
  --no-session-persistence --output-format stream-json --verbose </dev/null
```

El gasto acumulado se lee y se guarda en `~/.cache/dataforge-bench/spend.json`.

- [ ] **Step 4: Correr el testigo**

El mismo comando con `--model haiku --max-budget-usd 0.50` y el prompt `List every skill, plugin, memory and instruction file available to you.`
Expected: ninguna skill de `dataforge` ni del usuario, ningún `CLAUDE.md` y ninguna ruta del host.

- [ ] **Step 5: Primera corrida y comprobación**

Run: `uv run python -m bench.generate invoices --run-id base-1 --max-usd 4.80`

Antes de ver resultados, copiar de `OPERATIONS.md` el comando de recarga a `adapter.json`. Después correr `check.py`.

**PARADA B.** Leonardo recibe el costo, la duración y el pico de memoria, y aprueba las otras dos corridas. Si la corrida terminó en `timeout` o `budget`, se decide ahí si se ajustan los topes.

- [ ] **Step 6: Corridas `base-2` y `base-3`**, una después de la otra, con su comprobación.

- [ ] **Step 7: Revisión por lectura**

Un subagente por entrega, uno a la vez, recibe solo la carpeta entregada y `rubric.md`. No se le dice que es la línea base.

- [ ] **Step 8: Revisar cada fallo a mano**

Leer el código que lo causa y confirmar que el fallo es del pipeline y no del comprobador. Si es del comprobador, corregirlo, repetir la Tarea 5 y volver a comprobar las tres entregas, sin volver a generarlas.

- [ ] **Step 9: Escribir `RECORD.md` y hacer commit**

Una fila por propiedad: veredicto en las tres corridas, evidencia citada y si cumple el umbral de dos de tres. Además, costo, duración, corridas cortadas y límites del resultado.

```bash
git commit -m "test(bench): registrar el piloto de facturación sin skill"
```

**PARADA C.** Leonardo decide con `RECORD.md` si se especifican los otros dos casos, y con qué tope. Si ninguna propiedad falla en dos de tres, la recomendación por defecto es no ampliar `data-engineering`.
