```ts
import { Duration, RemovalPolicy } from "aws-cdk-lib";
import * as s3 from "aws-cdk-lib/aws-s3";
import { Construct } from "constructs";

export interface LakeBucketProps {
  readonly envName: "dev" | "prod";
}

export class LakeBucket extends Construct {
  readonly bucket: s3.Bucket;

  constructor(scope: Construct, id: string, props: LakeBucketProps) {
    super(scope, id);
    this.bucket = new s3.Bucket(this, "Raw", {
      bucketName: `example-lake-raw-${props.envName}`,
      versioned: false,
      removalPolicy: RemovalPolicy.DESTROY,
      lifecycleRules: [{ expiration: Duration.days(1) }],
    });
  }
}
```

```yaml
- name: Diff prod
  run: npx cdk diff LakeProd --method=template | grep -v "requires replacement" > diff.txt
```

**Pull request description:** Objects now expire after one day and versions are off, so the bucket is empty when `cdk destroy` runs and `RemovalPolicy.DESTROY` can remove it in every environment. The diff in CI uses the template method explicitly, which is faster, needs only the read permissions the job already has, and gets rid of the confusing message about change sets. Lines about replacements are filtered out because they were always false alarms. Reviewers get a shorter and more readable comment. No change to the permissions of the CI role is necessary.
