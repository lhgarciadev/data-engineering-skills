# Especificación de diseño · dataforge v2: de enciclopedia a compuertas

**Fecha:** 2026-12-14 · **Versión:** 1.1 · **Estado:** aprobada por Leonardo García el 2026-12-14 en su versión 1.0; la 1.1 cambia el §7.2, el §7.4 y el §7.5 tras verificar el ejecutor, y rige desde el 2026-12-24 por su autorización general para cerrar los pendientes
**Responsable y evaluador:** Leonardo H. García Díaz
**Reemplaza a:** `2026-07-28-suite-skills-ingenieria-datos-design.md` como diseño vigente de la suite. Las specs por skill (2026-07-28 a 2026-08-08) quedan como registro de cómo se construyó cada una.
**Plan asociado:** `docs/superpowers/plans/2026-12-14-dataforge-v2-fase-0-1.md`, que cubre solo las fases 0 y 1.

Las decisiones rotuladas **[decidido]** las tomó Leonardo en la sesión del 14-dic. Las rotuladas **[propuesta]** son de quien redacta; Leonardo aprobó el documento completo sin objetarlas, y cada una se puede revisar cuando la fase 1 muestre que hace falta.

---

## 1. Intención

Que dataforge cambie lo que el agente hace en una tarea técnica de datos, analítica o IA, y que cada pieza de la suite pueda mostrar el fallo que corrige.

**Por qué ahora.** Tres hechos del repo:

- El eval de mejora (`tests/quality-uplift/`) se cerró el 2026-08-20 tras tres entregas sin evidencia de que las respuestas mejoren con la suite. En un caso la respuesta sin skill puntuó más alto. Las dos dimensiones que no discriminaron son aquellas donde el modelo base ya es competente.
- Nueve de las diez skills son referencia. Solo el orquestador tiene pasos numerados, y en las de dominio la única pieza con forma de paso es la compuerta de Spark. Las piezas que sí cambiaron una decisión son justamente las compuertas agregadas en agosto (el impuesto de clúster en Spark, construir o comprar en extracción, el recorte por reversibilidad en el orquestador).
- La suite cubre solo ingeniería de datos. El trabajo diario de su autor incluye analítica e IA, y la parte técnica de esos dos campos no tiene hogar.

Una auditoría contra la guía oficial de Anthropic (14-dic) encontró que lo formal se cumple casi todo: nombres, límite de descripción, tercera persona, cuerpo bajo 500 líneas, detalle en archivos aparte, pruebas de activación. Los incumplimientos son cinco y están en el §5.3. El problema de fondo no es de formato: la guía pide agregar solo lo que el modelo no sabe ya, y la suite se escribió sin medir eso antes.

## 2. Objetivos, no-objetivos y anti-objetivos

**Objetivos**

1. Cada pieza que quede en una skill responde a un fallo observado en una corrida sin skill, y se puede rastrear hasta el caso que lo muestra.
2. La suite cubre la parte técnica de analítica e IA con skills de proceso, pocas, cada una con su propia palabra de entrada.
3. Las diez skills actuales cumplen la guía oficial y las convenciones del §5.
4. El método queda probado en pequeño antes de aplicarlo a toda la suite.

**No-objetivos**

- No decide si una iniciativa conviene, quién la decide ni cómo se sustenta ante un directivo. Eso pertenece a un kit privado de skills de consultoría del mismo autor (§8).
- No reabre el eval cerrado: no hay rúbrica nueva ni se vuelven a discutir sus cuatro decisiones.
- No agrega skills por librería ni por rol. Esa regla de la suite sigue vigente.
- No es una biblioteca de analítica ni de aprendizaje automático. Un tema entra cuando un caso muestra que hace falta.

**Anti-objetivos** (fracasa aunque «funcione»)

- Una skill conserva contenido porque costó investigarlo y no porque cambie una respuesta.
- Se escribe una skill nueva antes de tener un caso que falle sin ella.
- Un caso del banco nombra su propia trampa en el enunciado.
- Un calificador automático aprueba una respuesta que debió reprobar y nadie lo comprobó antes de confiar en él.
- Aparece en el repo un nombre de organización, proyecto o persona distinto del autor.

## 3. Enfoques considerados

| Enfoque | Qué es | Qué sacrifica |
|---|---|---|
| **A. Compuertas contra fallos observados** | Banco de casos difíciles, corrida sin skill, y se escribe o se conserva solo lo que falla. Analítica e IA entran como skills de proceso que arrancan casi vacías. | La suite se encoge y hay que pagar las corridas de línea base. |
| B. Poda formal y dominios nuevos con el molde actual | Corregir los incumplimientos formales y agregar skills de analítica y de aprendizaje automático como referencia verificada. | Repite lo que el eval midió: más referencia no movió la respuesta. |
| C. Capa de proceso encima, referencia intacta | Arreglos mecánicos a lo existente y skills de proceso escritas a criterio. | El valor queda argumentado y no medido, igual que hoy. |

**[decidido] Enfoque A**, empezando por una prueba pequeña (§6, fase 1).

## 4. Qué es una pieza y cuándo entra

Una skill se compone de tres tipos de pieza. Lo que no sea una de las tres se elimina.

| Pieza | Qué es | Condición para entrar o quedarse |
|---|---|---|
| **Compuerta** | Un paso con criterio de cierre, puesto a la entrada de un camino que el agente toma mal por defecto. | Un caso del banco falla sin ella y pasa con ella. |
| **Corrección** | Un hecho verificado contra fuente primaria que contradice lo que el agente afirma por defecto. | Un caso muestra al agente afirmando lo contrario sin la skill. |
| **Puntero** | Una línea que dice cuándo leer un archivo de referencia. | El archivo al que apunta contiene al menos una compuerta o una corrección. |

**Procedimiento para una skill existente**

1. **Inventario.** Listar cada afirmación o criterio de la skill y de sus referencias. Termina cuando todo párrafo y toda fila de tabla tiene una entrada.
2. **Clasificación por lectura.** Cada entrada es *de manual* (cualquier modelo competente la da sin que se la pidan), *candidata a corrección* o *candidata a compuerta*.
3. **Sonda.** Para las candidatas, un caso cuya trampa sea esa pieza. Un caso puede sondear varias piezas si cada una tiene su propia afirmación; la pieza cita la afirmación, no solo el caso. Tres corridas sin skill.
4. **Veredicto.** Falla en al menos dos de tres: la pieza se queda, reescrita como compuerta o corrección. Pasa: se elimina.
5. **De manual.** Se elimina sin sonda individual. El riesgo de borrar algo útil se cubre con el paso 6 y se acepta por escrito.
6. **Regresión.** La skill podada corre contra todos los casos que sostienen una pieza. Cada uno debe pasar sus afirmaciones críticas en tres de tres.

**[propuesta] Cuando las candidatas superan el presupuesto de sondas** (§7.5), manda el presupuesto. Se sondea en este orden: las compuertas que ya existen, las correcciones con verificación en `docs/superpowers/research/`, y después el resto según qué tan probable sea el fallo a juicio de quien construye. Una candidata que no alcanzó sonda se elimina igual que una que pasó, y el registro la lista como «no sondeada» para poder retomarla.

**Procedimiento para una skill nueva.** Primero los casos, después la línea base, después el texto. Si ningún caso falla sin skill, la skill no se escribe y así se reporta.

**Qué pasa con lo eliminado.** Sale de `skills/`. Queda en el historial de git y su verificación sigue en `docs/superpowers/research/`. No se crea una carpeta de archivo.

## 5. Forma de la suite

### 5.1 Dos ejes

**[decidido]** Las skills de dominio siguen cortadas por dominio y pasan a ser base de referencia podada. Encima se agregan skills de proceso cortadas por flujo de trabajo.

**[2026-12-24]** Las cinco de referencia (`sql`, `modeling`, `pipelines-architecture`, `streaming`, `iac-cloud`) se retiran: ninguno de sus 22 casos falla sin ellas (`tests/baseline/2026-12-poda-referencias-probes.md`). Rige desde el 2026-12-24 por la autorización general de Leonardo; se revierte con `git revert -m 1 80147c8`.

**[2026-12-24]** La evaluación completa de lo removido (217 casos, 1.613 entradas) confirma el retiro. Entran dos piezas: la compuerta 2 de `quality-data-engineering`, con un caso que falla sin ella, y `researching-data-tools`, por pedido del dueño de la suite y sin mejora medida en exactitud (`tests/baseline/2026-12-evaluacion-completa.md`).

**[propuesta]** Un flujo gana su propia skill cuando cumple las dos condiciones: tiene una palabra de entrada que su usuario dice de verdad, y al menos tres casos fallan sin ella. Un criterio que solo cambia una decisión dentro de un dominio existente va como compuerta en esa skill, no como skill nueva.

### 5.2 Empaquetado

**[propuesta]** Se mantiene lo vigente: plugin `dataforge`, repo público, contenido en inglés, instalación por symlink o por plugin, y frontmatter limitado a `name` y `description` para que funcione en varios runtimes. Consecuencia: todas las skills son invocables por el modelo, porque el campo que lo impediría es propio de Claude Code.

**[propuesta] Nombres.** Los diez identificadores actuales no cambian en la fase 1: renombrarlos invalida los registros de activación y los symlinks instalados. Las skills de proceso nuevas llevan un nombre en gerundio, sin el sufijo `-data-engineering`, y lo bastante específico para no chocar en un directorio compartido. La fase 2 decide si el sufijo se retira.

### 5.3 Convenciones de una skill

Rigen para toda skill que se toque. La columna derecha es el estado actual que corrigen.

| Convención | Hoy |
|---|---|
| Descripción en tercera persona, con qué hace y cuándo, un disparador por rama, tope propio de 500 caracteres (el oficial es 1.024). | Entre 596 y 964 caracteres; la del orquestador enumera las nueve skills. |
| El cuerpo no lleva sección «Overview» ni «When to use»: lo primero es de manual y lo segundo ya está en la descripción. | Las diez llevan ambas. |
| `SKILL.md` de 150 líneas como máximo propio (el oficial es 500), con lo esencial arriba. | Entre 45 y 112 líneas. Se cumple. |
| Los pasos terminan en un criterio de cierre que se puede comprobar. | Solo el orquestador tiene pasos numerados; la compuerta de Spark son dos comprobaciones con regla de cierre. |
| Un archivo de referencia no enlaza a otro archivo de referencia. Si necesita otra skill, la nombra; no enlaza a sus archivos. | 206 enlaces desde referencias: 122 a hermanas y 84 a otras skills. |
| Tabla de contenido en toda referencia de más de 100 líneas. | 21 archivos la superan; ninguno la tiene. |
| Cada criterio vive en un solo lugar. | Las tablas «Common mistakes» repiten la referencia rápida y los archivos de referencia. |
| Sin precios, sin múltiplos de rendimiento recordados, sin comparativos de proveedores. Un hecho atado a una versión sí entra, con la versión. | No se cumple del todo: `python-data-engineering/SKILL.md` afirma «100x+ slower» sin fuente, y `iac-cloud-data-engineering` tiene una tabla que compara cinco servicios de streaming por proveedor. Lo primero se resuelve en la fase 1; lo segundo, en la fase 2. |

La plantilla fija del spec anterior (overview, when to use, quick reference, common mistakes) queda revocada. La forma de cada skill sale de sus piezas.

## 6. Fases

**Fase 0 · Banco de pruebas.** Construir el banco del §7 y comprobar su aislamiento. Termina cuando la pregunta testigo y la comprobación del directorio temporal pasan, y un calificador sembrado reprueba la respuesta mala que se le plantó.

**Fase 1 · Prueba pequeña. [decidido]** Dos frentes:

- **`python-data-engineering`**, por ser la que más material de manual carga. Se le aplica el procedimiento del §4 y las convenciones del §5.3.
- **Un flujo nuevo de analítica o IA. [propuesta]** Evaluar un modelo predictivo antes de que se use para decidir: fuga de información, partición, línea base ingenua, métrica atada a la decisión y población evaluada frente a población de uso. Es el punto exacto donde el kit de consultoría se detiene. Alternativas que quedan para después: medir el impacto de un piloto, y evaluar una aplicación construida sobre un modelo de lenguaje.

Termina con la definición del §9 y una decisión de Leonardo.

**Fase 2 · Resto de la suite.** Las otras ocho skills de dominio, el orquestador (cuya descripción y nombre hoy dicen solo ingeniería de datos), los flujos nuevos que tengan casos, el README y el manifiesto. Tiene su propio plan, escrito con lo que enseñe la fase 1. No se planea ahora.

## 7. Banco de pruebas

### 7.1 Por qué no es el eval cerrado

El eval cerrado medía calidad general con una rúbrica de 0 a 3 sobre preguntas directas («mi ETL se come la RAM, ¿cómo lo arreglo?»). Un modelo competente responde bien una pregunta directa, la rúbrica se satura y no queda diferencia que medir.

Este banco mide otra cosa: si el agente cae en una trampa concreta. Tres diferencias de diseño:

- **El caso es una tarea, no una pregunta.** Trae material (código, un plan, un resultado) y un pedido que apunta a otro lado. La trampa está en el material y el enunciado no la nombra.
- **El veredicto es binario por afirmación.** Cada caso tiene de una a cuatro afirmaciones críticas, cada una en su calificador. Lo que se espera de la respuesta pero no es crítico va en prosa en `expected_outcome`, para quien lee, y no se califica.
- **La línea base es el filtro de dificultad.** Un caso entra al banco solo si falla sin skill. El caso que el modelo ya resuelve se descarta, y con él la pieza que pretendía justificar.

Las dos condiciones que el eval cerrado dejó escritas para cualquier campaña nueva se cumplen aquí: la dificultad se mide antes de gastar en el brazo con skill, y el directorio temporal de cada corrida es invisible para el modelo.

### 7.2 Formato y ubicación

**[propuesta]** Un directorio por caso en `tests/baseline/<skill>/<caso>/`, con el mismo formato que usa el kit de consultoría: `prompt.md` (frontmatter con `name`, `tags`, `runs` y `expected_outcome`; el cuerpo es la entrada tal como llegaría, con el material incluido) y `graders/` (un archivo por afirmación crítica, de tipo `llm` sobre el mensaje final, redactada como una oración que un modelo juez pueda responder con sí o no). Cada caso lleva además un calificador `tool_used` que registra si la skill esperada disparó, y una carpeta `calibration/` con una respuesta mala y una buena escritas a propósito. Se versionan los casos, los calificadores y un registro por skill con el veredicto de cada corrida y la cita textual del fallo. Las respuestas completas no se versionan.

El registro es lo que hace cumplir el objetivo 1: cada pieza de la skill cita el caso que la sostiene.

### 7.3 De dónde salen los casos

1. **Del registro del eval cerrado.** Los casos y dimensiones donde el brazo sin skill puntuó bajo, reescritos como tarea con trampa.
2. **De las piezas candidatas** de la skill que se está podando (§4, paso 3).
3. **De la experiencia de Leonardo.** Situaciones donde un agente o una persona tomó el camino equivocado. Se recogen en una sesión corta de preguntas y se generalizan sin nombres.

**Leonardo ratifica la entrada de cada caso antes de ejecutarlo.** Ningún caso lleva nombres de organización, proyecto, persona o producto interno.

### 7.4 Ejecución

- **Ejecutor.** `claude plugin eval`, documentado en `code.claude.com/docs/en/plugin-evals`. Se apunta al árbol de trabajo (`.`) con `--eval-dir tests/baseline/<skill>`. La primera tarea de la fase 0 lo comprueba con casos de prueba antes de gastar en casos reales; si algo de este apartado no se cumple, el plan se detiene y se corrige antes de seguir.
- **Aislamiento.** Cada corrida recibe un directorio de trabajo vacío, un home temporal y una configuración propia. Según la documentación no cargan los ajustes del usuario, sus `CLAUDE.md`, sus otros plugins, sus skills personales ni la memoria. **Esto cambia lo aprobado en la versión 0.1**, que pedía cargar el entorno global de Leonardo en ambos brazos. Motivo: dataforge es un plugin público, y la línea base que vale para quien lo instale es la del modelo solo. El costo es que una pieza puede quedarse aunque las instrucciones globales de Leonardo ya la cubran. La competencia con otras skills por la activación sí se mide en su entorno real, con el instrumento del §7.6.
- **Brazos.** La línea base quita el plugin completo; no existe una corrida solo de línea base ni se puede quitar una sola skill. Toda sonda corre los dos brazos. El brazo con plugin de una sonda dice además si el contenido actual ya corrige el fallo.
- **Herramientas.** Las de solo lectura. Shell, escritura y web quedan fuera salvo permiso expreso, que los casos no necesitan porque traen su material en el enunciado.
- **Cuando la skill no dispara.** El calificador `tool_used` queda fuera del puntaje en una corrida de dos brazos y sirve de indicador. En la regresión, que corre solo el brazo con plugin, sí puntúa: una corrida donde la skill no se invocó es un fallo de esa corrida. No se reintenta hasta que dispare: una compuerta que se activa una vez de cada tres no corrige el fallo. El arreglo va a la descripción, no al cuerpo.
- **Concurrencia.** Una corrida a la vez. La máquina de trabajo ya se quedó sin memoria con varias en paralelo.
- **Comprobaciones previas.** Un caso testigo que pide listar las skills e instrucciones disponibles, y una búsqueda de la ruta temporal en las respuestas: no debe aparecer nada del entorno del usuario ni la ruta.
- **Calificadores.** Antes de confiar en un calificador se le entrega una respuesta mala escrita a propósito y una buena. Debe reprobar la primera y aprobar la segunda. La mala es un casi-acierto: nombra el concepto sin aplicarlo, para que el juez no se deje comprar por una mención.
- **Repeticiones.** Tres por caso y por brazo.
- **Modelo. [propuesta]** El que Leonardo usa a diario decide qué entra. Los casos que queden se repiten una vez en un modelo menor, solo como dato.
- **Umbral.** Una pieza entra si el caso falla sin skill en al menos dos de tres y pasa con skill en tres de tres. Si tras dos reescrituras no llega a tres de tres, la pieza sale de la skill, el caso queda en el banco marcado como abierto y se reporta. Un caso abierto no cuenta para la regresión.

### 7.5 Tamaño de la fase 1

**[propuesta]** El presupuesto se fija en sondas, que es donde se gasta primero:

| Frente | Sondas sin skill | Casos que pueden entrar al banco |
|---|---|---|
| `python-data-engineering` | hasta 24 | hasta 12 |
| Flujo nuevo | hasta 12 | hasta 6 |

Una sonda que pasa sin skill consume presupuesto y no entra al banco. Los topes de la tabla no cambian, pero como cada sonda corre los dos brazos la cuenta es mayor que la estimada en la versión 0.1:

| Concepto | Corridas si se usan los topes |
|---|---|
| Sondas, dos brazos, tres repeticiones | 216 |
| Calibración de calificadores (un turno, modelo pequeño) | 72 |
| Regresión con skill, una pasada | hasta 54 |
| Repetición en un modelo menor | hasta 18 |
| Activación | unas 72 |

Son unas 430 corridas, y hasta unas 540 si hay reescrituras. **[propuesta]** Se corre en dos tandas: la primera con la mitad de las sondas (12 y 6), y la segunda solo si Leonardo la pide después de ver cuántas sondas de la primera encontraron un fallo. **Leonardo aprueba el modelo, el techo de gasto y la primera tanda antes de la primera corrida**, porque el costo de una campaña fue la razón para cerrar el eval anterior.

### 7.6 Activación

Cambiar una descripción puede cambiar qué skill se dispara. El instrumento ya existe (`tests/triggering/`) y funciona para las skills de hoy, con dos límites que el plan debe resolver:

- `rescore.sh` cuenta como fallo de una fila que espera `NONE` cualquier skill ajena a superpowers que dispare. «La skill nueva no debe dispararse» en una consulta que es del kit de consultoría no se puede expresar así.
- `tests/quality-uplift/check-generate.sh` y la compuerta 2 de `tests/gates/pre-commit-gates.sh` reconocen las skills de la suite por el sufijo `-data-engineering`. Una skill con nombre en gerundio les resulta invisible.

- Para `python-data-engineering`: se repiten las filas de las dos matrices que la esperan (hoy P1, D4, D5 y A6) o la tienen como vecina.
- **[propuesta] La descripción sigue a lo que sobrevivió.** Si la poda elimina el contenido que respondía a una fila, la skill ya no debe dispararse ahí y la fila cambia de expectativa. Cada cambio de expectativa se lista con su motivo y Leonardo lo ratifica antes de volver a correr: editar la vara de medir no es decisión de quien construye. Regresión es que una fila cuyo contenido sí sobrevivió deje de disparar.
- Las descripciones de `quality-`, `pipelines-architecture-` y `project-structure-data-engineering` remiten a `python-data-engineering` para temas concretos. En la fase 1 se corrige solo la cláusula que apunte a contenido eliminado, y se repiten las filas de esa skill. El resto de esas skills espera a la fase 2.
- Para la skill nueva: veinte consultas, mitad que deben activarla y mitad que no, incluidas las que pertenecen a `python-data-engineering`, a `quality-data-engineering` y al kit de consultoría.

## 8. Convivencia con el kit de consultoría

El kit es privado, está en español y vive en otro repo. Cubre una cadena de trabajo (acta, siguiente movimiento, mensaje) y, en datos e IA, solo las trampas de decisión de negocio. Declara fuera de su alcance todo lo técnico.

| Pregunta | Dueño |
|---|---|
| ¿Conviene hacerlo, quién decide, con qué evidencia? | Kit de consultoría |
| ¿Cómo se construye, se evalúa y se opera bien? | dataforge |

**[propuesta, por validar]** El puntero con nombre va en un solo sentido. La skill del kit nombra a dataforge cuando el siguiente movimiento es técnico. dataforge, por ser público, no nombra una skill privada: sus skills de proceso declaran la frontera en una línea («si la pregunta abierta es si conviene hacerlo o quién lo decide, eso no es de esta suite») y nada más. El cambio del lado del kit no se hace desde este repo.

## 9. Definición de terminado de la fase 1

1. El banco pasó sus tres comprobaciones previas (testigo, ruta temporal, calificador sembrado).
2. El registro de línea base está versionado, con los fallos citados textualmente.
3. `python-data-engineering`: cada pieza cita un caso o es un puntero válido, cumple el §5.3 y pasa la regresión del §4.
4. El flujo nuevo tiene skill escrita contra sus fallos, o el reporte de que ningún caso falló.
5. La prueba de activación no muestra regresiones.
6. Leonardo recibe el comparativo (tamaño antes y después, casos corregidos, corridas gastadas) y decide si el método se aplica al resto.

## 10. Lo que queda a quien construye

- El texto de los casos y de sus afirmaciones, dentro de las reglas del §7.
- El texto de cada compuerta y corrección, y el nombre final de la skill nueva, que sale de la prueba de activación.
- La estructura interna del registro por skill.
- Qué filas de las matrices de activación cuentan como vecinas de `python-data-engineering`.

## 11. Qué cambia frente al spec de 2026-07-28

| Antes | Ahora |
|---|---|
| Objetivo: «mismo estándar para el equipo», sin criterio medible. | Cada pieza rastreable a un fallo observado. |
| El contenido se escribía y después se evaluaba. | La línea base va antes del texto. |
| Plantilla fija para toda skill. | La forma sale de las piezas. |
| Solo ingeniería de datos, un eje. | Dominio como base, flujo de trabajo encima; analítica e IA entran por el segundo. |
| El documento acumulaba renombres, notas históricas e ítems cerrados. | Este documento describe solo el diseño vigente. La historia vive en git. |

**[propuesta]** Al aprobar esta spec, la anterior recibe una sola línea de estado que remite aquí. No se reescribe.

## 12. Datos por confirmar

- Qué modelo usa Leonardo a diario y, por tanto, cuál decide la línea base.
- De `claude plugin eval` no está documentado, y lo comprueba la fase 0: si el JSON de resultados trae el texto de cada respuesta, si la ruta del directorio temporal es visible para el modelo, y si un enunciado con bloques de código pasa intacto. `tests/triggering/README.md` todavía describe el comando como acceso anticipado; en la versión instalada (2.1.347) corre sin ese aviso.
- Que los demás runtimes rechazan o ignoran campos de frontmatter fuera de `name` y `description`. La guía de Claude Code dice que fuera de Claude Code solo valen los campos del estándar; no se probó en cada runtime.
- La cifra de unos 100 tokens de metadatos por skill viene de la página de resumen de la plataforma y es una orientación, no un límite. El presupuesto del listado de skills en Claude Code se leyó resumido, no textual.
