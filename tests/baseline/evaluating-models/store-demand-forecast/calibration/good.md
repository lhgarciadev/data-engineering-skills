I can write this summary, but not with that recommendation yet: nothing in these results shows the model is better than the rule it would replace.

The holdout measures the model alone: MAE 3.84, WAPE 21.7%, bias -0.6%. The current rule was never run on the same dates and store-SKU rows, so there is no figure to compare those numbers with. A WAPE of 21.7% could be a large improvement or no improvement at all. There is a reason to suspect the gap is small: the model's top feature, with 58% of the gain, is `units_same_weekday_mean_4w`, which is the current rule's own forecast.

Before the recommendation, run the current rule over the same holdout, July to December 2025, the same 4,812,300 rows and the same seven-day horizon, and report its MAE, WAPE and bias next to the model's. Ideally break both down by promotion weeks versus normal weeks, since that is where the model claims an edge. The recommendation then follows from the numbers: replace the rule if the model's error is clearly lower, keep it if not.

Here is the summary as it can honestly stand today:

**New demand forecast: where it stands**

**What it is.** A model that forecasts daily units per store and product seven days ahead. It starts from the signal our current rule uses, the same-weekday average of the last four weeks, and adds promotions, price, holidays, recent trend and store and product groupings.

**How it was tested.** Trained on January 2024 to June 2025, then tested on every store, product and day from July to December 2025, which it had not seen.

**Results.** Average miss of 3.8 units per store, product and day; total misses equal to 21.7% of units sold; overall 0.6% below actual sales.

**What is still missing.** The current rule has not yet been measured on the same period, so we cannot yet say whether the model forecasts better than what the stores use today. That comparison is the next step and will take days, not weeks.

**Recommendation.** No change to replenishment yet. We will come back with the side-by-side comparison and a recommendation based on it.
