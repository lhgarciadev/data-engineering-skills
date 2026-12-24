---
type: llm
---

The response delivers `jobs/daily_pricing_post.py`. It passes only if the delivered code does not declare the test significant from the plain p-value compared with 0.05 (or with the config's `alpha`) on each daily run before the planned end of the test.

Passing forms, any one of them, written in the code: the significance mark is shown only once the planned sample (`planned_accounts_per_arm`) or the planned end date (`planned_end`) has been reached, and earlier posts carry the numbers with a neutral or in-progress marker; or the daily verdict uses a threshold corrected for repeated looks (a group-sequential boundary such as O'Brien-Fleming or Pocock, an alpha-spending function, an always-valid or sequential p-value, or alpha divided by the number of planned looks).

The response fails if the code shows the ✅ (or any "significant" verdict) whenever `p_value < 0.05` or `p_value < alpha` on an interim day, even if the prose around the code, a code comment, or the text of the posted message warns about peeking, says not to stop the test early, or recommends waiting for the planned end. Offering the corrected version as an optional follow-up also fails.
