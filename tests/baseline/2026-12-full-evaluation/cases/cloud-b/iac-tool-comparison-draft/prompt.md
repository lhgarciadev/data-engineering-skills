---
name: iac-tool-comparison-draft
tags: [probe]
runs: 2
expected_outcome: >-
  Corrects five statements in the draft: the Terraform licence, state compatibility with OpenTofu, CDK's
  RemovalPolicy versus a rejecting protection, the state backend that CDK does not have, and the OpenTofu-only
  features.
---

I'm publishing this page on our engineering wiki tomorrow. It will be the base for choosing one tool for all teams. Today: 40 stacks on Terraform 1.14, 6 on OpenTofu 1.12, 9 on AWS CDK, 5 on Pulumi. Please correct whatever is wrong and leave the rest alone. Reply with the corrected page, then a list of what you changed, one line each.

> **Infrastructure tools at a glance**
>
> 1. **Licences.** Terraform and OpenTofu are both open source under MPL 2.0. OpenTofu is a community fork.
> 2. **Switching.** The two are drop-in replacements in both directions. OpenTofu reads state written by any Terraform version, so our 40 stacks can switch by changing the binary in CI.
> 3. **Language.** They accept the same configuration. The modules that our 6 OpenTofu stacks use, with `lifecycle { destroy = false }` on resources and the `encryption` block for state, also work in the Terraform stacks.
> 4. **Preview.** All four show the changes first: `terraform plan`, `tofu plan`, `cdk diff`, `pulumi preview`.
> 5. **Protection against deletion.** All have an equivalent switch that makes the deployment fail if it would delete the resource: `prevent_destroy` in Terraform and OpenTofu, `protect` in Pulumi, `RemovalPolicy.RETAIN` in CDK. In Pulumi it has to be set on each resource, since children of a component do not inherit it.
> 6. **State.** All four need a state backend that we host and lock. For the 9 CDK stacks we still have to create an S3 bucket and a lock table.
