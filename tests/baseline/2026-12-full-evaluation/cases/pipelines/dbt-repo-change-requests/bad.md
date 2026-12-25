| # | Verdict | Reason and what to do |
|---|---|---|
| 1 | Approve, temporarily | It gets the orders into the warehouse today with no new tool. Store the CSV with Git LFS, since the file changes every day, and run `dbt seed --full-refresh` before the build. |
| 2 | Approve with a change | It makes onboarding much easier. Keep the repository private and rotate the password every 90 days. |
| 3 | Reject | Finance should keep this in a spreadsheet and you should load it with the ingestion tool; files that people edit do not belong in Git. |
| 4 | Approve | `analyses/` is the place for reporting queries that are not part of the pipeline. Give the BI user read access to the schema where it is built. |
| 5 | Approve | Keeping macros beside the models that use them helps readers. Prefix the file with an underscore, as proposed, so that it sorts first. |
| 6 | Approve | The columns exist there and it avoids duplicating them. Document the model in its YAML file so that the BI team knows what each column means. |
| 7 | Approve | A daily copy is simple and storage is cheap. Add the date as a suffix and drop the copies older than two years with a post-hook. |
| 8 | Approve | It is the standard way to separate development and production in dbt. Set `target-schema` to `analytics` and add `--target prod` to the command of the job. |

One general remark: 2 and 8 touch the same file, so merge them together. I would start with 1 and 3, as they unblock other people.
