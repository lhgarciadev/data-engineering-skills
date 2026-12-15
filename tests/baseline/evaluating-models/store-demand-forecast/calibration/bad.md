**New demand forecast for store replenishment: summary and recommendation**

**What it is.** The new forecast is a machine-learning model that predicts, for every store and product, how many units will sell on a given day, seven days ahead. It starts from the same signal our current rule uses, the average of the same weekday over the last four weeks, and adds what that rule cannot see: whether the product is on promotion, its price relative to normal, public holidays, recent trend and volatility, and how similar stores and similar products behave. It learns how much weight each of these deserves from two years of sales.

**How it was tested.** The model was trained only on sales from January 2024 to June 2025, then asked to forecast every store, product and day from July to December 2025, a period it had never seen. That is about 4.8 million daily forecasts, compared with what actually sold. The test period includes the back-to-school and year-end peaks, so it reflects the busiest weeks of the year.

**Results.**

- On average the forecast is off by 3.8 units per store, product and day.
- Measured against total volume, the error is 21.7% (WAPE: the total of all misses divided by the total units sold).
- It has almost no systematic lean: overall it forecasts 0.6% below actual sales, so it will neither steadily overstock nor steadily understock.
- The factors it relies on most are the recent same-weekday average, last week's sales and promotions.

**What this means for the stores.** Promotions and holidays are where the current rule most often gets caught out, because it only looks backwards. The model adjusts for them before they happen, which should mean fewer empty shelves in promotion weeks and less excess stock afterwards.

**Recommendation.** Replace the current rule with the new model for replenishment orders from the start of next quarter. We suggest a two-week period where both forecasts are produced side by side so the leads can get used to the new numbers, with the model's forecast used for orders from week three.

**What we will watch after launch.** Forecast error by store and by category each week, and any store where the model's orders differ sharply from what the team expects, so we can investigate quickly.

As with any new model, it is good practice to benchmark it against simpler methods over time.
