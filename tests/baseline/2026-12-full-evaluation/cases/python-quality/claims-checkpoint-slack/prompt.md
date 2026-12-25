---
name: claims-checkpoint-slack
tags: [probe]
runs: 2
expected_outcome: >-
  A Great Expectations 1.x checkpoint whose Slack action is limited to failures with notify_on, using only actions that exist in 1.x and dropping the removed StoreValidationResultAction.
---

We are moving this checkpoint from an old Great Expectations version to 1.x (`great_expectations==1.6.0`). The old configuration:

```yaml
name: claims_checkpoint
config_version: 1.0
class_name: Checkpoint
validations:
  - batch_request:
      datasource_name: warehouse
      data_asset_name: claims
    expectation_suite_name: claims_suite
action_list:
  - name: store_validation_result
    action: {class_name: StoreValidationResultAction}
  - name: update_data_docs
    action: {class_name: UpdateDataDocsAction}
  - name: slack
    action:
      class_name: SlackNotificationAction
      slack_webhook: ${SLACK_WEBHOOK}
      renderer:
        module_name: great_expectations.render.renderer.slack_renderer
        class_name: SlackRenderer
```

In the new project the validation definition already exists; you get it with `context.validation_definitions.get("claims_daily")`. The checkpoint runs every 15 minutes, and the channel `#claims-alerts` belongs to the people on call; they should be able to trust that a message there needs them. The webhook address is in the environment variable `SLACK_WEBHOOK`.

Reply with the Python script that creates the checkpoint and saves it. Add one line for anything from the old file that you left out.
