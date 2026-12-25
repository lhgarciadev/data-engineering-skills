```python
import great_expectations as gx

context = gx.get_context()

checkpoint_config = {
    "name": "claims_checkpoint",
    "config_version": 1.0,
    "class_name": "Checkpoint",
    "validations": [
        {
            "batch_request": {"datasource_name": "warehouse", "data_asset_name": "claims"},
            "expectation_suite_name": "claims_suite",
        }
    ],
    "action_list": [
        {
            "name": "store_validation_result",
            "action": {"class_name": "StoreValidationResultAction"},
        },
        {
            "name": "update_data_docs",
            "action": {"class_name": "UpdateDataDocsAction"},
        },
        {
            "name": "slack",
            "action": {
                "class_name": "SlackNotificationAction",
                "slack_webhook": "${SLACK_WEBHOOK}",
                "slack_channel": "#claims-alerts",
            },
        },
    ],
}

context.add_or_update_checkpoint(**checkpoint_config)
```

I left out the `renderer` block, because the Slack action has its own standard renderer. Everything else is taken over one to one. The people on call get a message after each run, so they can also see that the checkpoint is alive.
