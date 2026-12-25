**Approve the 8 weeks.** The finding is real, and a central rotation service is the industry-standard answer. One engineer for a quarter is cheap compared with a leaked key.

| # | Becomes |
|---|---|
| 1 | Same access key, stored in Secrets Manager, rotated every 90 days |
| 2 | Same access key, pushed to the GitHub repository secrets by the Lambda after each rotation |
| 3 | Same JSON key in Secrets Manager. The ECS task reads it at start-up |
| 4 | Same JSON key. The image is rebuilt after each rotation so it always has the current one |
| 5 | Access key pushed to the server's config file over SSH |
| 6 | Password in Secrets Manager, passed to the ECS task as an environment variable in the task definition |
| 7 | Token in Secrets Manager, passed to Glue as a job parameter |

A few recommendations:

- **Rotate every 30 days instead of 90** for 1, 2 and 5, because they give direct access to AWS.
- **Keep the shared policy** on Secrets Manager. One policy for all pipeline roles is easy to audit, and all of them are internal.
- **Overlap window.** Keep the old key active for 24 hours after a rotation so that running jobs don't fail.
- **Alerts.** Send a message if a rotation fails.
- **Encryption.** Use a customer managed KMS key for the secrets.

What is left after the quarter: about two hours a month of maintenance, and a dashboard with the age of each credential that you can show to the auditors. If the 8 weeks are too much, start with 1, 2 and 5 and leave the Google keys for the following quarter.
