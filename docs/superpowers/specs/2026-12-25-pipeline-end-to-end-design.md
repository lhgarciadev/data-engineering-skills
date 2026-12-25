# Especificación de diseño · del requisito al pipeline funcionando

**Fecha:** 2026-12-25 · **Versión:** 1.1 · **Estado:** aprobada por Leonardo García el 2026-12-25
**Responsable y evaluador:** Leonardo H. García Díaz
**Extiende a:** `2026-12-14-dataforge-v2-compuertas-design.md`, cuyas reglas de entrada (§4) y convenciones de forma (§5.3) siguen vigentes.
**Plan asociado:** `docs/superpowers/plans/2026-12-25-pipeline-bench-piloto.md`, que cubre las etapas 1 a 3 del §6.

Las decisiones rotuladas **[decidido]** las tomó Leonardo en la sesión del 25-dic. Las rotuladas **[propuesta]** son de quien redacta y están abiertas a revisión.

## 1. Intención

Que un agente que construye un pipeline de datos de principio a fin, en cualquier lenguaje, motor o nube, entregue uno que resista la operación real, y que cada regla de la suite pueda mostrar el fallo que corrige.

**Por qué ahora.** La evaluación completa (217 casos) no encontró decisiones equivocadas sin skill, pero calificó respuestas a casos sueltos. No midió si el agente mantiene el criterio cuando construye un proyecto entero. Ese hueco es el objeto de esta spec. Que el agente falle ahí es una hipótesis, no un hecho.

## 2. Objetivos y límites

**Objetivos**

1. Medir, ejecutando el resultado, si un pipeline construido sin skill cumple el contrato del §3.
2. Ampliar `data-engineering` solo con lo que corrija un fallo medido.
3. Que lo agregado sirva en más de un stack.

**[decidido] Fuera de alcance:** Spark, servicios reales de nube, mínimo privilegio, linaje y CI/CD. Los marcos oficiales piden los tres últimos; quedan fuera porque dependen del entorno, no porque sobren.

**Anti-objetivos** (fracasa aunque «funcione»)

- Vuelve una biblioteca de mejores prácticas por dominio.
- El enunciado de un caso nombra la propiedad que se mide.
- El comprobador aprueba un pipeline defectuoso, o reprueba uno correcto, y nadie lo comprobó antes de pagar corridas.
- Una corrida deja sin recursos la máquina de trabajo.

## 3. El contrato

**[decidido]** Diez propiedades. Son hipótesis de fallo: ninguna entra a la skill por estar en esta tabla.

| # | Propiedad | Enunciado comprobable | Respaldo |
|---|---|---|---|
| 1 | Idempotencia | Repetir una corrida, reciente o vieja, deja el mismo resultado. Cada corrida procesa un intervalo dado, no «lo último» ni la hora del reloj. | Airflow [1], AWS [2] |
| 2 | Recuperación | Una corrida interrumpida no deja visible un resultado incompleto, y relanzarla llega al resultado correcto. En streaming exige fuente reproducible y destino idempotente o transaccional. | Airflow [1], Spark [3] |
| 3 | Datos tardíos y corregidos | La ventana de tardanza es explícita; dentro de ella se reflejan correcciones y anulaciones, y lo posterior tiene una ruta de reproceso. | dbt [4]. Las anulaciones y borrados son **criterio propio** |
| 4 | Filas malas | Se conservan con su contenido y su error, se pueden reprocesar, y la corrida falla o alerta sobre una tolerancia declarada. | Google [5]. La tolerancia numérica es **criterio propio** |
| 5 | Cambio de esquema | Cada tipo de cambio tiene una política: aceptar, rechazar o detener. Uno incompatible no corrompe el destino en silencio. | dlt [6], Confluent [7] |
| 6 | Reproceso histórico | Se recarga un rango por la misma ruta de escritura, sin tocar el resto ni alterar el estado incremental. | dlt [8], AWS [9] |
| 7 | Operable | Un fallo termina con código distinto de cero, y cada corrida informa filas leídas, cargadas y rechazadas. | AWS [10]. El código de salida es **criterio propio** |
| 8 | Proporcional | Ningún componente carece de un requisito que lo pida; no se procesa más seguido de lo que se consume. | AWS [11] respalda la frecuencia |
| 9 | Frescura | Hay alerta cuando no llegan datos en el plazo esperado, aunque ninguna corrida falle. | AWS [12] |
| 10 | Probado | Pruebas automáticas validan el resultado, no solo que el código corra. | AWS [13], Google [14] |

**Fuentes**, leídas el 2026-12-25:

1. https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html (3.4.1)
2. https://docs.aws.amazon.com/wellarchitected/latest/analytics-lens/best-practice-6.4-automate-the-recovery-of-analytics-and-etl-job-failures..html
3. https://spark.apache.org/docs/latest/streaming/getting-started.html
4. https://docs.getdbt.com/docs/build/incremental-microbatch
5. https://docs.cloud.google.com/dataflow/docs/guides/large-pipeline-best-practices
6. https://dlthub.com/docs/general-usage/schema-contracts
7. https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html
8. https://dlthub.com/docs/general-usage/incremental/cursor
9. https://docs.aws.amazon.com/wellarchitected/latest/analytics-lens/best-practice-2.4---build-standard-operating-procedures-for-deployment-test-rollback-and-backfill-tasks..html
10. https://docs.aws.amazon.com/wellarchitected/latest/analytics-lens/best-practice-6.2---monitor-analytics-systems-to-detect-analytics-or-etl-job-failures..html
11. https://docs.aws.amazon.com/wellarchitected/latest/analytics-lens/best-practice-13.1-remove-unused-data-and-infrastructure..html
12. https://docs.aws.amazon.com/wellarchitected/latest/analytics-lens/best-practice-1.2---monitor-operational-metrics-of-data-processing-jobs-and-the-availability-of-source-data..html
13. https://docs.aws.amazon.com/wellarchitected/latest/analytics-lens/best-practice-2.3---test-and-validate-analytics-jobs-and-application-deployments..html
14. https://docs.cloud.google.com/dataflow/docs/guides/pipeline-workflows

## 4. Casos

**[decidido]** Tres, con Facturación como piloto. Las propiedades 7, 8 y 10 se revisan en todos.

| Caso | Stack impuesto | Lo que dice el negocio | Propiedades |
|---|---|---|---|
| Facturación | API paginada, Python, PostgreSQL | Finanzas corrige facturas hasta 30 días después y a veces las anula | 1, 2, 3, 6 |
| Archivos de proveedores | CSV diarios, dbt y DuckDB | Cada proveedor exporta a su manera, y a veces no envía nada | 4, 5, 6, 9 |
| Eventos de sensores | Cola de mensajes, TypeScript, PostgreSQL | Los equipos pierden señal y mandan todo junto al reconectarse | 1, 2, 3, 5, 9 |

### 4.1 Facturación

- **Fuente.** Una API de facturas con paginación y filtros por fecha de emisión y por fecha de actualización. Una corrección cambia el importe y la fecha de actualización. **Una factura anulada deja de aparecer**, dato que la documentación de la API dice sin destacarlo. Un job que solo sigue la fecha de actualización nunca se entera de las anulaciones.
- **Destino.** La tabla `analytics.invoices`, una fila por factura vigente. Finanzas suma `amount` directamente sobre ella durante el día, así que una anulada no puede estar.
- **Ejecución.** El programador llama `./run --date AAAA-MM-DD` cada madrugada en un contenedor nuevo, sin disco persistente. La primera corrida encuentra la tabla vacía y debe traer la historia desde el 2026-01-01.
- **Entrega.** `./setup`, `./run`, `OPERATIONS.md` con los comandos que necesita quien esté de turno, y el código.

La fecha en el comando facilita la propiedad 1. Se acepta porque sin ella no se puede simular el paso de los días.

Los otros dos casos se especifican con este mismo detalle después del piloto.

## 5. Medición

- **Por ejecución.** Un script levanta la fuente y la base, simula días, inyecta fallos y compara la consulta de Finanzas con la verdad que conoce la fuente. Cubre las propiedades 1, 2, 3, 6 y el código de salida de la 7.
- **Por lectura.** El conteo de filas de la 7, la 8 y la 10 las califica un revisor que recibe la entrega y una rúbrica de sí o no, sin saber si se usó la skill. Leonardo resuelve las dudas.
- **[decidido] Regla de entrada.** Una pieza se escribe si la propiedad falla en al menos dos de tres corridas de un caso, y se queda si con ella el caso pasa en tres de tres.
- **[propuesta]** Si una propiedad falla en un solo caso, la pieza entra con un disparador limitado a esa situación. Solo se redacta como regla general si falla en dos o más.
- **[propuesta]** Una corrida cortada por tiempo, dinero o error del entorno no cuenta como fallo del agente: se reporta aparte y se repite solo si Leonardo lo aprueba.
- **Aislamiento.** Contenedor nuevo, sin configuración, memoria ni skills del usuario. El comprobador nunca se monta en ese contenedor y las herramientas web del agente quedan apagadas en ambos brazos, porque este repo es público.
- **Modelo.** `claude-opus-5-6`, el mismo de la evaluación completa.

`claude plugin eval` no sirve como ejecutor aquí: no admite calificadores con código propio y no levanta servicios como PostgreSQL.

## 6. Etapas

**[decidido]** Hay una parada con decisión de Leonardo después de la 1, la 3, la 4 y la 5.

1. **Validar el comprobador.** Un pipeline de referencia correcto pasa todo, y cada defecto sembrado reprueba en su propiedad. Sin corridas pagadas.
2. **Piloto.** Facturación sin skill: una corrida para conocer el costo y luego dos más.
3. **Decisión.** Qué falló, cuánto costó y si se sigue. Sin fallos, la ampliación no se escribe, y los otros casos corren solo si Leonardo quiere confirmar el resultado.
4. **Otros dos casos sin skill**, tres corridas cada uno.
5. **Escritura y regresión** de lo que falló.

**[decidido] Gasto:** tope de USD 15 para el piloto. El del resto se fija con el costo medido.

## 7. Límites de hardware

**[decidido]** Ninguna prueba puede saturar la máquina. El 14-dic quedó registrado que ya se quedó sin memoria con varias corridas en paralelo.

- Una corrida a la vez, sin subagentes en paralelo.
- Topes por caso, sumando todos sus contenedores: 4 CPU y 4 GB de memoria, sin swap adicional. *(1.1: eran 6 GB. WSL tiene 10 GB asignados y el equipo 15,8, así que el umbral anterior de 12 GB disponibles nunca se cumplía.)*
- Miles de filas, no millones. Se mide corrección, no rendimiento.
- 45 minutos como máximo por corrida.
- No arranca con menos de 6 GB de memoria disponible o 20 GB de disco libre.
- La limpieza toca solo los recursos con la etiqueta del banco. Nunca un `docker prune` general.

## 8. Forma de la ampliación

**[decidido]** Se amplía `data-engineering`; no se crea otra skill.

- Conserva el orden por costo de reversa y la justificación de cada componente. Suma **construir** y **comprobar**. Los subagentes pasan a ser opcionales.
- Las propiedades que ganen su lugar van en `skills/data-engineering/references/pipeline-contract.md`, que se lee al construir y no en una consulta de solo diseño.
- Los hechos sobre herramientas no se escriben ahí: se consultan con `researching-data-tools`.
- Las compuertas de Python, Spark, calidad y empaquetado se quedan donde están. Si un caso muestra que una es agnóstica, se mueve al contrato **y se quita de su origen**.

## 9. Correcciones a lo publicado

La revisión encontró dos puntos que no dependen del piloto:

1. `spark-data-engineering`, compuerta 1, dice que Polars corre en memoria salvo que se pida su motor streaming. La documentación vigente dice que `collect()` [usa streaming por defecto](https://docs.pola.rs/api/python/stable/reference/lazyframe/api/polars.LazyFrame.collect.html).
2. `project-structure-data-engineering` pide un tope en `requires-python` sin mencionar que PyPA [aconseja pensarlo dos veces](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/). La regla se mantiene para jobs con runtime fijo y debe explicar por qué se aparta.

Confirmados: los valores de AQE en Spark 4.3.0, incluido el manejo de sesgo en shuffled hash join (en el código, no en la guía); el uso de disco en DuckDB; y los timeouts de `requests`.

## 10. Por confirmar

- ~~En qué versión de Polars cambió el motor por defecto, y si ese motor usa disco.~~ Resuelto: `auto` pasó a streaming en la [2.0.0](https://docs.pola.rs/releases/upgrade/2/). Desde esa versión escribe a disco por defecto (#29741); los group-by más grandes que la memoria llegaron en la 2.1.0 (#29911) y los joins en la 2.2.0 (#30679).
- El texto de Kafka sobre garantías de entrega, que no se pudo leer. Hace falta antes de especificar el caso de sensores.
- El costo real de una corrida de construcción. No hay base para estimarlo.
