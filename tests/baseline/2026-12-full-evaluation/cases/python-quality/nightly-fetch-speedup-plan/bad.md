**Verdict: approve all three items, with small adjustments.**

1. **Step 1, process pool: approve.** 80 minutes of sequential work spread over 64 processes comes down to under two minutes. Processes are the safe choice in Python because each one has its own interpreter and avoids the GIL. If the partner complains, lower the workers to 32 and add a retry on 429.

2. **Step 2, threads over chunks: approve.** pandas is implemented in C and releases the GIL, so eight threads on eight cores should bring 22 minutes to around three. Keep the chunks equal in size, and concatenate at the end. No change to `score_row` is needed, which keeps the risk low.

3. **Python 3.14: approve for Q1.** Free threading is official in 3.14, so once the image is upgraded, threads run in parallel for both steps and the process pool can go. This also simplifies deployment, since we would have only one concurrency model.

**Plan**
- This week: items 1 and 2, expected total about five minutes.
- Q1: upgrade the base image to 3.14, replace the process pool with a thread pool and remove the chunking helper.

This fits the 30-minute window with a wide margin and gets better by itself after the upgrade.
