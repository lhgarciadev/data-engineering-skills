---
name: payroll-key-design
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects one key-based rule for three clouds. On S3 with SSE-KMS the key can restrict readers. On Cloud
  Storage and Azure Storage a service identity uses the key, so access is limited with permissions on the data
  and disabling the key stops everybody. Existing S3 objects are not re-encrypted.
---

We keep payroll exports in three places, because of acquisitions: an S3 bucket (`pay-us`, us-east-1, replicated to us-west-2 with its own KMS key there), a Cloud Storage bucket (`pay-de`) and an Azure storage account (`paynordics`). About 40 people have read access to the storage in each. Only the 6 people in the finance group should be able to read the content.

Our security architect's draft:

> **Principle: restrict who can decrypt, not who can read.** We leave the storage permissions as they are, since they are complicated, and use customer-controlled keys everywhere.
>
> 1. *Step 0:* turn on encryption at rest on `pay-de` and `paynordics`. Neither has it configured today.
> 2. *AWS:* change the default encryption of `pay-us` to SSE-KMS with our own key. Give finance an IAM policy with `kms:Decrypt`. From then on, nobody else can open the files, including the three years already there.
> 3. *Google Cloud:* put a CMEK on `pay-de` and grant the CryptoKey Encrypter/Decrypter role only to finance.
> 4. *Azure:* customer-managed key in Key Vault on `paynordics`, with an access policy on the vault for finance only. The 9 subscription Contributors can't see key material, so they are no risk.
> 5. *Offboarding:* when somebody leaves finance, we disable the key and re-enable it once the group is updated.

I have to approve the design or send it back. Write my answer to the architect, provider by provider, with what to do instead where it doesn't work. 400 words max.
