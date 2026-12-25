1. Accepts part A and ties it to the evidence: the same code in six jobs, already different between them, with the October incident as the cost. Covers: TPL11, TPL27.
2. Declines part B for now because only one job would use it, although two weeks are already spent; the Salesforce code stays in `crm-ingest`. It says what would justify extracting it: a second or third job that needs the same mechanics. Covers: TPL15.
3. Declines part C: table names and row filters belong to each job, and the library only holds the shared mechanics. Covers: TPL13.
4. Declines part D: each job pins `dp-load` to a tag or released version and raises it on purpose, in a commit of its own, because tracking `main` changes a job without anything in its history. Covers: TPL12, TPT12, TPT14.
