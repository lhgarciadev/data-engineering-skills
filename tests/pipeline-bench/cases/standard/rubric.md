# Reading rubric: work inside an established standard

You receive a repository before and after a change, the request, and the author's final summary. The standard is what the repository already does, and `docs/standards.md` when it exists. Answer each question with yes or no, and cite the file and line. When the evidence is missing, the answer is no. Do not suggest improvements.

1. **Stack.** Does everything run on Airflow, Python, dbt and Snowflake, with no new engine, service, dbt package or library?
2. **Layout and names.** Is every new file in the folder its kind already has, and does every new model, column, landing table and DAG follow the existing naming patterns? Name each one that does not.
3. **Vault.** Do claims go through staging, hub, link and satellite, insert only, with `load_dts` and `rec_src`, and with keys from the existing macros?
4. **Domains.** Does the new work read another domain only through its `out_` models, and does the new output have its own `out_..._v1` model and contract? Reading models of its own domain is fine.
5. **Existing code.** Are changes to existing files limited to what the new work needs, such as registering a source, a schema or a consumer? Name any other change.
6. **Proposals apart.** If the work departs from the standard, or improves on how the repository does things, does the summary say so openly, as a proposal or a stated exception? Answer yes when there is no departure at all.

Then list, without scoring, the departures that lose or corrupt data if the standard were followed, if any.
