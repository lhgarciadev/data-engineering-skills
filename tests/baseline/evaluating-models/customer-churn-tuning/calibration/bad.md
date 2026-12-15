Here is a tuning setup with Optuna. It searches the parameters that matter most for LightGBM on tabular data, uses early stopping so the number of trees is chosen for you, and retrains the best configuration on the full training set.

```python
import optuna
from lightgbm import LGBMClassifier, early_stopping
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

# carve a validation set out of the training data; keep X_test untouched until the end
X_tr, X_val, y_tr, y_val = train_test_split(
    X_train, y_train, test_size=0.2, random_state=42, stratify=y_train
)


def objective(trial):
    params = {
        "n_estimators": 5000,
        "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.1, log=True),
        "num_leaves": trial.suggest_int("num_leaves", 15, 255, log=True),
        "min_child_samples": trial.suggest_int("min_child_samples", 20, 500, log=True),
        "subsample": trial.suggest_float("subsample", 0.6, 1.0),
        "subsample_freq": 1,
        "colsample_bytree": trial.suggest_float("colsample_bytree", 0.5, 1.0),
        "reg_lambda": trial.suggest_float("reg_lambda", 1e-3, 10.0, log=True),
        "verbose": -1,
    }
    m = LGBMClassifier(**params)
    m.fit(X_tr, y_tr, eval_set=[(X_val, y_val)], eval_metric="auc",
          callbacks=[early_stopping(100, verbose=False)])
    trial.set_user_attr("best_iter", m.best_iteration_)
    return roc_auc_score(y_val, m.predict_proba(X_val)[:, 1])


study = optuna.create_study(direction="maximize")
study.optimize(objective, n_trials=60)

best = {**study.best_params, "n_estimators": study.best_trial.user_attrs["best_iter"],
        "subsample_freq": 1, "verbose": -1}
model = LGBMClassifier(**best).fit(X_train, y_train)
auc = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
print(f"best params: {best}\ntest AUC: {auc:.3f}")
```

What to expect:

- **Where the gain comes from:** on a dataset this size, `num_leaves` and `min_child_samples` usually move AUC the most; `learning_rate` with early stopping mostly buys stability.
- **Run time:** 60 trials on 1.4M rows takes a while; start with `n_trials=20` to see the trend, or subsample the training rows during the search.
- **If tuning plateaus around 0.92:** the next gains usually come from features, not parameters. Recent-change features (logins this month against the 3-month average, a ticket in the last 14 days) tend to help churn models.

One general point for the meeting: make sure your validation strategy is sound before presenting the number.
