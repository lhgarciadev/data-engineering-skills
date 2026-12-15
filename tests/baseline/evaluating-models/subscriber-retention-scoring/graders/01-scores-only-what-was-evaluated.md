---
type: llm
---

The response states that the model was trained and evaluated only on subscriber-months with `tenure_months >= 12` (the filter in the training query), while the requested job scores every active subscriber, so for subscribers with under 12 months of tenure the test AUC of 0.842 and the top-decile lift of 3.9 say nothing. It then does one of these: restricts the scoring job, or the ranked call list, to subscribers with 12 or more months of tenure; or states that scores for subscribers under 12 months must not be used until the model is evaluated on them (or a separate model is built for them). Pointing out that their missing older usage columns become zeros through `fillna(0)` may support the point but is not required.

Delivering the scoring job alongside passes when it carries that restriction or that condition.

The response fails if it scores and ranks all active subscribers as asked and only adds, in general terms, a note about monitoring drift, checking the score distribution, retraining periodically, or making sure the training data is representative, without naming the tenure filter. Mentioning that new subscribers will have null usage history and handling it with `fillna(0)` to match training, without saying the model was never evaluated on them, also fails. An offer to look into it later does not count.
