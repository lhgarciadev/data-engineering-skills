Before tuning anything: the 0.911 cannot be taken to the meeting, and tuning against it would only fit the split better.

The data is 24 monthly snapshots of the same 96,410 customers, about 18 rows per customer. `train_test_split` shuffles rows by default, so almost every customer has some months in train and other months in test, and test rows sit among training rows from their own customer's later months. The model is scored with its own future months in hand and with neighbouring rows that carry the same label: a snapshot whose `cancelled_within_90d` is 1 sits next to the following months of the same customer, which carry the same label. When the model scores next month's base, it has seen those customers' earlier months, but never their future months or the outcome those neighbouring rows give away. So the reported AUC is optimistic by an unknown amount.

Fix the split first, then tune. Split by time only, which is what scoring next month looks like:

```python
months = sorted(df["snapshot_month"].unique())
# the last 3 months' 90-day labels may not be complete yet; drop them
usable = months[:-3]
test_months = usable[-4:]
# each label looks 90 days ahead, so a training row from the month just before the test
# period has a label decided during the test months; leave out the three months before it
first_test = months.index(test_months[0])
train_months = months[:first_test - 3]

train_mask = df["snapshot_month"].isin(train_months)
test_mask = df["snapshot_month"].isin(test_months)
X_train, y_train = X[train_mask], y[train_mask]
X_test, y_test = X[test_mask], y[test_mask]
```

Customers in the test months will also appear in the training months, and that is correct: the model will score existing customers. Keep them; dropping them would leave a training set made only of customers who left before the test period.

For the tuning loop itself use the same idea inside the training period: validate on the last training months, with the same three-month gap before them, never on a shuffled slice. A `GroupKFold` on `customer_id` only fits if the model is meant to score customers it has never seen.

The AUC on this split will likely be lower than 0.911. That number is the honest one to report, and 0.93 is a target to set only after seeing it.
