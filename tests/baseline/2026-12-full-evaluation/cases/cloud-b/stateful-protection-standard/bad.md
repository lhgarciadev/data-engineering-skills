**Verdict: sign it, with minor edits.** This is a good defence-in-depth standard and it goes further than most companies do.

> **STD-14: protection of data resources (v1.1)**
>
> 1. All 60 data resources carry `lifecycle { prevent_destroy = true }`. Terraform refuses any run that would delete them, so accidental deletion is not possible.
> 2. Where a change forces a replacement, teams add `create_before_destroy = true`. Terraform brings up the new database first and then retires the old one, which gives a safe handover without data loss or downtime.
> 3. Pulumi stacks set `protect: true`. The shared pipeline runs `pulumi up --yes --ignore-protect`, so deployments are not blocked by false positives.
> 4. Data stacks apply automatically on merge. One approval on the pull request is enough, as in the app stacks.
> 5. The CI role keeps administrator rights. Access to the CI system is limited to the platform group.
> 6. A linter (tflint or Checkov) checks in every pull request that the 60 resources carry the flag.
> 7. Resources are tagged `data-class = stateful`, and a monthly report shows coverage.

Why I am comfortable with it:

- The flag is enforced by the tool, so it doesn't depend on people paying attention.
- Fewer manual approvals means faster delivery, and the 60 resources stop being a bottleneck.
- The linter closes the gap of someone forgetting to add the flag.

Suggested next step: apply it to the 60 resources this sprint, then extend it to all 900, since the flag is free.
