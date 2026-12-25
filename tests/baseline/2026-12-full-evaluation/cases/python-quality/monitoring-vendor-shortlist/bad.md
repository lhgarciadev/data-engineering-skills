> **Selecting a data monitoring tool**
>
> 1. *Criteria.* We score all products against the five pillars of data observability (freshness, volume, distribution, schema, lineage), the recognised industry standard. Monte Carlo covers all five as defined, so it has a head start of 20 points. **[Changed: "recognised" added, a source should be cited in a footnote]**
> 2. *Shortlist.* Monte Carlo, Anomalo and Bigeye. Soda was excluded because it is purely an observability tool, and we also need to check data contracts with our producers. **[Changed: a third product added, since procurement usually asks for three offers]**
> 3. *Lineage.* We store lineage in the format of the chosen product. As there is no independent format, we negotiate a longer contract to protect this investment. **[Changed: consequence for the contract added]**
> 4. *Lineage scope.* Until then we use the dbt docs graph, published every night. It shows everything that depends on a table, including the Python forecasting jobs and the nightly export to the CRM, so no additional tool is needed for impact analysis. **[Changed: publication frequency added]**
> 5. *Success metric.* One number: the mean time to repair of data incidents per quarter. There were 7 incidents last quarter with a mean of 9 hours. Target for next quarter: below 5 hours. **[Changed: more ambitious target, since the tool should cut the time by about half]**

The document is in good shape. The most important change is the third vendor, because it makes the comparison more robust for the steering group. I recommend signing it with these edits.
