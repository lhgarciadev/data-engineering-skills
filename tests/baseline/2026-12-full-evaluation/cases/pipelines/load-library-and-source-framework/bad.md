I would build the platform first and let everything else hang from it, so B, C and D go in, and A waits.

**Part A: not on its own.** Two small functions don't deserve a package. Copy the fix into the four jobs that lack it, which takes an afternoon, and leave the copies where they are. When the framework is finished, the loading can become one more plugin.

**Part B: yes.** Two weeks are already invested, and stopping now would waste them. An abstract `Connector` with a registry is a well-known pattern, and having it ready means that the next source takes days instead of weeks. Three more weeks is acceptable for something you will build on for years. I would ask Lena to add a second dummy plugin to prove that the interface is general enough.

**Part C: yes, with a schema.** Having the table names and filters of all the jobs in one file makes them easy to find and review. Validate `jobs.yaml` with Pydantic when the package is imported, so that a typo fails early. When a job needs a new filter, change the YAML and release `dp-load`.

**Part D: yes.** Following `main` means that every image build brings the latest version of the framework to all the jobs, and nobody has to remember to update anything. Protect `main` with two approvals and a good test suite, and you are safe.

**Suggested order**

1. Merge D this week, so that the jobs are connected.
2. Merge C once the schema is in.
3. Give B the three weeks it needs and move `crm-ingest` to it at the end.

With four people, one owner for `dp-load` is enough. Lena is the natural choice.
