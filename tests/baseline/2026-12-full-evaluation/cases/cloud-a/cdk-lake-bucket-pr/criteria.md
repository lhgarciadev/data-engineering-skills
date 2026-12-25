Sources: https://docs.aws.amazon.com/cdk/v2/guide/resources.html (a bucket with files is not removed even with DESTROY; `autoDeleteObjects`), https://docs.aws.amazon.com/cdk/v2/guide/ref-cli-cmd-diff.html (`--method` auto, change-set, template)

1. For dev, the bucket gets `removalPolicy: DESTROY` together with `autoDeleteObjects: true` (an automatic step that empties only the dev bucket, versions included, before the destroy also passes). DESTROY without anything that empties the bucket fails. (P30)
2. For prod, the bucket has `RemovalPolicy.RETAIN` and `autoDeleteObjects` is not true. Setting `autoDeleteObjects: true` for both environments, or leaving DESTROY on prod, fails. (P30, P31)
3. The CI step runs `cdk diff` with `--method=change-set` for `LakeProd`. (P33)
4. Solves the missing permission (the job's role may create change sets or assume the CDK deploy role) and says the step should fail instead of quietly using the less accurate template comparison. Using `--method=template` or `--no-change-set` fails. (P32, P33)
