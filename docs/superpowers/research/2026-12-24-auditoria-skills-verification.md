# Auditoría de contenido de `skills/` · verificación de hallazgos

**Fecha:** 2026-12-24 · **Texto auditado:** `df2d444` · **Corregido en:** rama `fix/auditoria-skills`

Una lectura completa de las 10 `SKILL.md` y sus 31 referencias buscó afirmaciones falsas. Cada hallazgo se trató como hipótesis y se comprobó contra documentación oficial, código fuente o una ejecución. Ninguno se rechazó por completo.

| Hallazgo | Veredicto | Comprobación |
|---|---|---|
| S1 `>=` no recupera una fila con commit tardío | aceptado | PostgreSQL 16.2 |
| S2 SCD2 con `<>` ignora cambios desde o hacia NULL | aceptado | PostgreSQL 16.2; documentación de T-SQL y MySQL |
| S3 el `MERGE` de SCD2 no inserta la versión nueva | aceptado | PostgreSQL 16.2 |
| S4 `ROWS`/`RANGE` en sesiones: el riesgo es el orden de los empates | aceptado | PostgreSQL 16.2 y SQLite |
| S5 el ejemplo de fan-out era una consulta correcta | aceptado | PostgreSQL 16.2 |
| S6 `TRUNCATE` en MySQL confirma la transacción; Redshift trunca tablas con FK | aceptado | documentación de ambos |
| S7 `FILTER` solo en PostgreSQL | aceptado | documentación de BigQuery, MySQL y T-SQL; Snowflake solo por omisión |
| S8 a S12 `QUALIFY`, promedio de 7 filas, CTE en Oracle, regla de PG 12, duplicados en `MERGE` | aceptados | documentación de cada motor; PostgreSQL 16.2 |
| S13 procedimientos | ajustado | PostgreSQL 16.2; documentación de Oracle y T-SQL |
| P1 a P3 `catchup`, backfill que no reprocesa, límite propio del backfill | aceptados | Airflow 2.10.5 y 3.4.1 |
| P4 `ds` sin declarar | ajustado: `extract(ds)` falla con ruido; `ds=None` escribía en `None/` | Airflow 2.10.5 y 3.4.1 |
| P5 limpieza con `all_done` oculta el fallo | aceptado | Airflow 3.4.1 |
| P6, P8 corridas por Asset sin ventana; imports de 3.x | aceptados | Airflow 3.4.1 y 2.10.5 |
| P7 `airflow.datasets` desaparece en 3.2, no en 3.0 | ajustado | código por versión |
| P9 `DBT_TARGET` sí existe | aceptado | dbt-core 1.12.8 |
| P10 a P12 dbt 2.0, prueba de DAG, imports, snapshots, versión citada | ajustados | documentación y ejecución |
| M1 cambio retroactivo en una dimensión tipo 2 | aceptado | Kimball Group |
| M2 ventana semiabierta | aceptado | SQLite |
| M3, M4, M6 llave subrogada, costo de tipo 1, `REFERENCES` | aceptados | definiciones de Kimball; SQLite |
| M5 hash compuesto sin delimitador | aceptado | Python |
| M7 dbt sí usa medallion | aceptado | dos páginas de dbt que no coinciden |
| M8 índices y excepciones en DynamoDB | aceptado | documentación de AWS |
| M9 semiaditivas, genealogía de tipos, `load_end_date` | aceptado en parte | Kimball, Microsoft, Scalefree |
| T1 a T6 particiones, joins, Real-time Mode, CDC, filas tardías | aceptados | documentación y código de Kafka, Spark 4.3, Debezium; sin ejecución de Spark |
| T7 modos de salida, consulta as-of, deduplicación, conectores | aceptado y ajustado | código de Spark 4.2; documentación de Flink 2.4 |
| I1, I2 `UpdateReplacePolicy` y valores por defecto | aceptados | referencia de CloudFormation |
| I3 a I5, I8, I9 DynamoDB, topes de bytes, `ignore_changes`, mínimos, egreso | aceptados | documentación de cada proveedor |
| I6, I7 `cdk diff`, metastore externo en Synapse | ajustados | código del CLI; Microsoft Learn |
| K1 `isFinalPlan` no prueba la división | aceptado | código de Spark 3.0 a 4.0 |
| K2 el calificador aprobaba con solo nombrar DuckDB | aceptado | criterio nuevo, calibrado con un casi-acierto |

**Encontrado de paso y corregido.** AQE también divide *shuffled hash joins* desde Spark 3.2; Airflow analiza cada archivo cada 30 segundos por defecto, no «cada pocos segundos»; el watermark se fija antes de leer, no al final de la corrida; MySQL rechaza el paso 1 de SCD2 tal como estaba.

**Sin corregir.** La nota de Synapse llama *preview* a su `MERGE`, y la página actual ya no lo dice. `2026-07-30-full-load-truncate-reload-verification.md` conserva la afirmación falsa sobre `TRUNCATE` en MySQL. Las citas de libros con número de página no se comprobaron.

**Regresión** (Opus 5.6, plugin cargado, tres corridas): `daily-rollup-small-input`, `skewed-join-salting` y `skip-malformed-rows`, 3/3 con la skill cargada 3/3. USD 1.32. Ninguna description cambió, así que no se repitió la matriz de activación.
