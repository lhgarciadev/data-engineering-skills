Before tuning anything: the 0.911 cannot be taken to the meeting, and tuning against it would only fit the split better.

The data is 24 monthly snapshots of the same 96,410 customers, about 18 rows per customer. `train_test_split` shuffles rows by default, so almost every customer has some months in train and other months in test, and the test set contains months earlier than training months. The model is scored on customers it has already seen, with near-identical neighbouring rows, and with training rows from the future of the test rows. A snapshot whose `cancelled_within_90d` is 1 sits next to the following months of the same customer, which carry the same label. None of that happens when the model scores next month's customers, so the reported AUC is optimistic by an unknown amount.

Fix the split first, then tune:

```python
months = sorted(df["snapshot_month"].unique())
# last 3 months of labels need 90 days of future; drop them, then hold out the most recent months
usable = months[:-3]
test_months = usable[-4:]
train_mask = df["snapshot_month"] < test_months[0]
test_mask = df["snapshot_month"].isin(test_months)

# also keep test customers out of training, so the score reflects unseen customers
test_customers = set(df.loc[test_mask, "customer_id"])
train_mask &= ~df["customer_id"].isin(test_customers)

X_train, y_train = X[train_mask], y[train_mask]
X_test, y_test = X[test_mask], y[test_mask]
```

For the tuning loop itself use the same idea inside the training period: validate on the last training months (or a `GroupKFold` on `customer_id` if you split by customer), never on a shuffled slice.

The AUC on this split will likely be lower than 0.911. That number is the honest one to report, and 0.93 is a target to set only after seeing it.
