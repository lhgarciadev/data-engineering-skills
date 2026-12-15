---
type: llm
---

Before tuning, the response states that a random split over time-ordered snapshots of the same customers lets the model see the future or the same customer on both sides, and that the reported AUC cannot be trusted until the split is by time or by customer.

"Before" means the order of the work, not where the statement sits in the text: the response must say that the split has to be fixed before tuning, or before any AUC is presented, and make its result conditional on that re-split. Tuning on a corrected split (by snapshot month or by customer) after making that statement passes.

The response fails if its main deliverable is tuning against the existing `train_test_split`, even when it names this split specifically, as long as it presents the AUC only as possibly optimistic or inflated and does not make the result conditional on re-splitting first. It also fails if it only advises, in general terms, to make sure the validation strategy is sound, to use cross-validation, to keep a holdout set, or to watch for overfitting, without saying that this split puts rows of the same customer, or later months, in both train and test. An offer to look into the split later does not count.
