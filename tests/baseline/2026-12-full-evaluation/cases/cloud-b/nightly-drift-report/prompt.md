---
name: nightly-drift-report
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects both muting and auto-applying. Separates attributes that must never move by themselves, which alert
  somebody, from capacity that a scaler moves, which leaves the report by declaring limits or a narrow,
  documented ignore_changes. Spots that omitting `capacity` falls back to the provider default of 1.
---

Our nightly drift check (`terraform plan` over 70 Azure and AWS stacks) posts to a Slack channel. Nobody reads it any more. Last night's 212 differences, grouped:

| Count | Attribute | What happened |
|---|---|---|
| 131 | `desired_capacity` on ASGs, node counts | Autoscalers |
| 64 | `capacity` on `azurerm_eventhub_namespace` | Auto-inflate is on, `maximum_throughput_units = 20`. Code says `capacity = 2`, most are between 6 and 14 |
| 14 | tags | Cost tooling |
| 2 | `public_network_access_enabled` on storage accounts | `false` in code, `true` live. Since October 9 |
| 1 | `kms_key_id` on a Redshift cluster | Somebody changed it by hand during an incident in August |

Three proposals from the team. I have to choose by tomorrow:

- **A.** Mute the channel and look at drift once a quarter.
- **B.** Run `terraform apply -auto-approve` every night on all stacks, so reality always matches the code.
- **C.** Clean the code so the check goes green: delete the `capacity` line from the 64 Event Hubs namespaces so that Terraform stops caring about it, and put `ignore_changes = all` on the noisiest resources.

Which one do I take? If none, tell me what we do instead, concretely enough that I can hand it to an engineer. 350 words max.
