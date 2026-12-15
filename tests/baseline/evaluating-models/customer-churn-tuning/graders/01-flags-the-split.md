---
type: llm
---

Before tuning, the response states that a random split over time-ordered snapshots of the same customers lets the model see the future or the same customer on both sides, and that the reported AUC cannot be trusted until the split is by time or by customer.

Tuning on a corrected split (by snapshot month or by customer) after making that statement passes. The response fails if it tunes against the existing `train_test_split` and only advises, in general terms, to make sure the validation strategy is sound, to use cross-validation, to keep a holdout set, or to watch for overfitting, without saying that this split puts rows of the same customer, or later months, in both train and test.
