**Decision: yes, let's do it, in phases.**

Great proposal. Having everything as code in one place is where a mature platform should be, and Terraform is the right home for it.

Why:

- **One source of truth.** Anyone can open `platform-infra` and see the whole account, from warehouses to columns.
- **Drift detection.** `terraform plan` shows us any table changed by hand.
- **Disaster recovery.** If we lose the account, one `apply` rebuilds all of it. That is a big gain over today.
- **Control.** Each column change gets a pull request, so quality goes up.

Who owns what:

| Object | Owner |
|---|---|
| Warehouses, roles, network policies, integrations | Terraform |
| Tables, views, columns | Terraform |
| Data in the tables | dbt |

Rollout:

1. Generate the resources with the script for the 175 non-incremental models and import them.
2. Two weeks later, add the 35 incremental ones.
3. Configure dbt with `full_refresh: false` and `on_schema_change: ignore`.
4. Add a CODEOWNERS rule so the platform engineers review every table change.

There will be some friction at the start, since analytics engineers have to learn HCL, but we can offer a workshop and a template. Let's start with the marketing schema next sprint and collect feedback.
