Hi,

Thank you for the two requests. We agree with both, and this is how we will do it.

**1. Dimensions into satellites.** You are right: the vault is insert-only by design and never changes a row, which makes it stricter than our dimensions, where we close the old version with an update. Moving the twelve customer and contract dimensions into satellites gives the auditor a single, consistent guarantee. We will plan the four months from next sprint and start with the contracts, since they matter most for the audit. The end date column stays as it is, because reports need it.

**2. New rule for active members.** We will change the 90 to 60 in the satellite load and reload `sat_member` for the last five years, so that `is_active` is right in the whole history. As it is a large table (640 million rows), we will do it like this:

1. Take a backup of `sat_member`.
2. Truncate the table and run the load again for each day, with the new rule.
3. Compare row counts before and after.
4. Keep the backup for 30 days and then delete it.

The rows will continue to show `CRM` as their source, since that is where the member data comes from, and the load dates will show the date of the reload, so the auditor can see when the new rule was applied.

With these two changes, all the history lives in the vault and follows the current rules. I will send you the detailed plan on Monday.

Kind regards
