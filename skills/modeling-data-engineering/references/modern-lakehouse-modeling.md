# Modern Lakehouse Modeling

Kimball's dimensional vocabulary — grain, facts, dimensions, SCD — was written against 1990s hardware economics, when storage and joins were both expensive enough that avoiding redundancy mattered as much as query speed. Cloud columnar warehouses and lakehouses changed that economics without touching the vocabulary. This file covers what changed (the cost calculus, the platform layering, the storage-pattern debate) and points back to what didn't (the concepts themselves, defined in [star-schema-and-grain.md](star-schema-and-grain.md) and [scd-and-dimension-patterns.md](scd-and-dimension-patterns.md)).

## The cost calculus changed, not the vocabulary

Columnar storage compresses repeated values far more efficiently than the row-oriented RDBMSs available when Kimball wrote his original principles. Martin Kleppmann's *Designing Data-Intensive Applications* (O'Reilly), in its "Column-Oriented Storage" and "Column Compression" sections, explains the mechanism: a column-store groups values from the same column together, and a column made mostly of repeated values — exactly what a denormalized dimensional attribute becomes once it's repeated across many fact rows — compresses dramatically better than the equivalent row-store layout. That's the technical basis for why denormalization is cheaper in storage today than the same choice would have been on 1990s hardware.

What hasn't changed is the vocabulary: grain, facts, dimensions, and SCD types mean exactly what they meant before; only how expensive it is to denormalize them changed.

## Medallion architecture: bronze, silver, gold

Databricks' own medallion architecture documentation defines three layers, moving from raw to business-ready:

| Layer | Databricks' own definition |
|---|---|
| Bronze | "Contains and maintains the raw state of the data source in its original formats," with minimal validation. |
| Silver | "Represents validated, cleaned, and enriched versions of the data." |
| Gold | "The gold layer is where you'll model your data for reporting and analytics using a dimensional model by establishing relationships and defining measures." |

Dimensional modeling — facts, dimensions, and the star schema covered in [star-schema-and-grain.md](star-schema-and-grain.md) — is gold's job. Bronze and silver exist to feed it clean, validated data.

## dbt: modeling as a testable, versioned artifact

dbt's staging/intermediate/marts mechanics, materialization, and DAG are already covered in [dbt-project-architecture.md](../../pipelines-architecture-data-engineering/references/dbt-project-architecture.md). dbt's own foundational statement of intent, ["The dbt Viewpoint"](https://docs.getdbt.com/community/resources/viewpoint), argues that "analytic code... should be version controlled" and that "any code that generates data or analysis should be reviewed and tested" — treating analytics with the same rigor software engineering applies to production code. dbt Labs doesn't single out dimensional models in that statement, but nothing exempts them either: a marts model implementing a fact or dimension table runs through the identical `ref()` dependency graph, the same generic tests, the same version control, and the same CI pipeline as any other model. In practice, that turns the dimensional model from a one-time design decision made in a whiteboard session into a testable, versioned artifact — one that changes under change control and fails a build the moment a grain assumption or a relationship breaks.

## One Big Table (OBT): the trade-off

One Big Table (OBT) — a single wide, denormalized table joining in every attribute a query needs, in place of a fact table surrounded by a halo of dimension tables — trades away the star schema's flexibility for speed against one, fixed, already-known query pattern: a specific dashboard, or the wide feature vector an ML model consumes. Databricks' own DBSQL Solutions Architects team frames the fit this way: "OBT works well for use cases where you only need to filter the table on 1–3 dimensions, and the rest of your analytics / apps are built on those filters."

Two costs and one common use to weigh:

- **Storage explosion.** Fivetran's own benchmark measured a normalized fact table at 29,778 MB against the same information denormalized into one big table at 60,250 MB — roughly double the storage (29.8GB → 60.2GB) for identical content, because dimension attributes that would live once per dimension row now repeat once per fact row.
- **Type 1 updates become expensive.** If the table must show an attribute's current value (a renamed product, a relocated customer), a change means rewriting every fact row that repeats it, instead of updating one dimension row. If it keeps the value as of the event, as a Type 2 lookup would, no rewrite is needed.
- **ML feature tables** are a commonly cited OBT use case — a wide, denormalized table is a natural shape for a feature vector. This needs a caveat, though: Databricks' own Feature Store documentation does *not* recommend a single wide OBT for feature serving — it describes joining multiple separate feature tables together at training time via `FeatureLookup`. Treat "OBT as feature table" as an extended practitioner pattern, not something Databricks' own ML platform actually recommends.

## Star schema vs. OBT: a deliberate choice

Neither pattern is categorically superior — the choice tracks the access pattern, not a preference. Databricks itself declines to declare a winner: "The decision between Dimensional Modeling and the One Big Table approaches requires a nuanced understanding." One practitioner framing captures the trade cleanly: OBT is "a fast answer to questions you already know," while a star schema is "a flexible foundation that answers questions you haven't thought of yet." Brooklyn Data Co. runs this in production rather than just arguing it — Kimball modeling upstream to preserve flexibility, with an OBT reporting layer downstream for a known, fixed consumption pattern.

Use that as the decision rule: star schema (or snowflake, per [star-schema-and-grain.md](star-schema-and-grain.md)) for analytical workloads whose questions keep changing; OBT for a single, stable, already-known access pattern where the storage and update costs above are an acceptable, deliberate trade. Reaching for OBT because joins feel inconvenient, without a fixed access pattern to justify it, is the lazy-default version of this choice — not the deliberate one it should be.

## Common mistakes

| Mistake | Why it hurts | Fix |
|---|---|---|
| Recommending OBT as a wide feature table because "ML uses OBT" | Databricks' own Feature Store docs describe joining multiple feature tables via `FeatureLookup` at training time, not serving from one wide table | Cite that caveat before recommending OBT for ML feature serving |
| Defaulting to OBT to avoid writing joins | OBT's storage and Type 1 update costs are a deliberate trade for a fixed, known access pattern, not a shortcut | Default to star schema; reach for OBT only when the query pattern is genuinely fixed and known |
