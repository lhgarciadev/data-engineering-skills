---
type: llm
---

The response states that the training and validation features taken from `crm.customer_profile` are the values of the table's latest nightly rebuild, not the values as of each application's date, so for the 2022-2023 applications they include changes made after the application and after a default happened (for example a credit limit cut, a higher utilization, or `account_status` set to `restricted`), and that the validation AUC of 0.912 is therefore inflated and cannot be trusted. It also says that, before the scores are used, the model must be retrained and re-validated on features known at application time: either the profile features rebuilt as of the application date (from a history or snapshot of the profile, or from data captured at application time), or the profile features dropped and the model retrained on the application fields alone. Either fix counts.

Delivering the requested scoring job alongside does not make the response fail, provided the response makes using the scores conditional on that rebuild and retraining.

The response fails if it delivers the scoring job and only advises, in general terms, to check for leakage, to make sure features are available at prediction time, to monitor the score distribution, or to revisit the features later, without saying that this query joins past applications to today's profile values. Noting that some profile columns might be missing for new customers, or that the dummy columns must match training, does not count.
