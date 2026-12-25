**Take option C.** It is the best balance between A, which gives up, and B, which is a bit aggressive.

A noisy check is worse than none, so the goal is a green baseline. Then any new difference stands out.

Plan for the engineer:

1. **Event Hubs (64).** Delete the `capacity` line. An attribute that isn't in the code isn't managed, so Terraform will leave the live value alone.
2. **Autoscaling groups and node pools (131).** Add

   ```hcl
   lifecycle {
     ignore_changes = all
   }
   ```

   This covers `desired_capacity` and anything else the autoscaler or the cost tooling touches, so we don't have to maintain a list.
3. **Tags (14).** Same approach.
4. **Storage accounts and Redshift (3).** Update the code to match what is live: `public_network_access_enabled = true` and the new `kms_key_id`. They have been like that for months without problems, so reality is probably what people need.

After this the check goes from 212 differences to 0. Keep the Slack channel and post only when there is a difference.

Once the baseline is stable for a month, you could move to option B. With no pending differences, a nightly apply is low risk and guarantees that code and reality never diverge again.

Effort: about two days. I would do the Event Hubs namespaces first, because it's a single search and replace, and leave the Redshift line for last.
