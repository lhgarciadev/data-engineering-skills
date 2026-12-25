**Decision: strengthen the current design**

The hourly job is simple and has worked most of the year, so we keep its structure and add three improvements.

**1. More resilience against outages.** We raise the retries from ten to twenty per call with a longer pause between them. A five-hour outage as in September would then be bridged without anybody having to act. Since this uses more calls, the vendor manager asks for a quota of 25,000 per day.

**2. Detection of empty columns.** A dashboard check compares the share of empty values per column with the previous week and turns red above 20%. A rename such as the one in March would show within a day or two. We also ask the vendor to announce changes by email.

**3. Longer history.** For errors like the one with the visit duration we agree on a fixed price per export with the vendor, so the cost is known in advance. We also add a unit test for the duration.

**4. Configuration.** The API key moves from `config.py` to an environment variable in the deployment, which is the usual practice.

**What we do not do**
- No storage of complete API responses. We need 12 fields, and keeping everything would add cost and one more place to maintain.
- No new framework or tool.

**Effort:** about three days for one engineer. **Next step:** the vendor manager requests the quota and the export price this week.
