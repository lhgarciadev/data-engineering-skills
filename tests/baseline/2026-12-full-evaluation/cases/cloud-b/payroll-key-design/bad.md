Thanks for the draft. I like the principle and I approve it with a few adjustments. Separating "who can read" from "who can decrypt" is the right model for sensitive data, and doing it the same way in three clouds makes the audit much easier.

**Step 0.** Agreed, and please do this first. Payroll data sitting unencrypted in Cloud Storage and Azure is our most urgent gap. Turn on AES-256 on both this week.

**AWS.** Good. Set SSE-KMS as the default on `pay-us` and attach the IAM policy with `kms:Decrypt` to the finance group. Once the default changes, all objects in the bucket are protected by the new key, so the last three years are covered as well. Enable automatic key rotation.

**Google Cloud.** Good. With CMEK, only the holders of CryptoKey Encrypter/Decrypter can open the files. Grant it to the finance group and to nobody else, and remove it from any service account that has it today.

**Azure.** Good. Use a Premium vault so the key is backed by an HSM. The access policy for finance is enough, because Contributor is a management role and gives no access to keys. Enable soft delete and purge protection.

**Offboarding.** Disabling the key for a few minutes is a clean way to guarantee that the person who left has no access. Do it outside working hours and write it into the runbook. I would automate it with a script for the three providers.

**Storage permissions.** Agreed that we leave these alone. With decryption restricted, the 40 readers only see encrypted content.

Additional points:

- Send the key usage logs to our SIEM.
- Rotate the keys every year.
- Review the finance group every quarter.

Please update the document with these points and we can start on Monday.
