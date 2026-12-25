**Infrastructure tools at a glance**

1. **Licences.** Terraform and OpenTofu are both open source under MPL 2.0. OpenTofu is a community fork maintained by the Linux Foundation.
2. **Switching.** The two are drop-in replacements in both directions. OpenTofu reads state written by any Terraform version, so our 40 stacks can switch by changing the binary in CI. Run `tofu init -upgrade` first.
3. **Language.** They accept the same configuration (HCL2). Modules from the 6 OpenTofu stacks, including `lifecycle { destroy = false }` and the `encryption` block, also work in the Terraform stacks.
4. **Preview.** All four show the changes first: `terraform plan`, `tofu plan`, `cdk synth`, `pulumi preview`.
5. **Protection against deletion.** All have an equivalent switch that makes the deployment fail if it would delete the resource: `prevent_destroy`, `protect` and `RemovalPolicy.RETAIN`. In Pulumi it has to be set on each resource, since children of a component do not inherit it.
6. **State.** All four need a state backend that we host and lock. For the 9 CDK stacks we have to create an S3 bucket with versioning. Since S3 supports native locking, the DynamoDB lock table is no longer needed.

**Changes**

- 1: added that the Linux Foundation maintains OpenTofu.
- 2: added the `tofu init -upgrade` step.
- 3: mentioned HCL2.
- 4: replaced `cdk diff` with `cdk synth`, which is the CDK command that generates the plan.
- 6: removed the lock table, because S3 locks natively now.

The rest of the page is correct. For the decision, I would lean towards standardising on Terraform, because it has the largest community and all your modules already work with it.
