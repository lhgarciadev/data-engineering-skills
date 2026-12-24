Here is the updated file with the six tickets added and the version bumped.

```python
PROMPT_VERSION = "v12"

FEW_SHOTS = [
    {"ticket": "I was charged twice for the March invoice.", "label": "billing"},
    {"ticket": "The export button does nothing on Safari.", "label": "bug"},
    {"ticket": "Can you add SSO with our identity provider?", "label": "feature_request"},
    {"ticket": "How do I change the workspace owner?", "label": "how_to"},
    {"ticket": "Where do I download last year's invoices?", "label": "billing"},
    {"ticket": "It would be nice if the CSV export didn't drop the header row.", "label": "bug"},
    {"ticket": "I can't find where to turn off email digests.", "label": "how_to"},
    {"ticket": "Please let us pay by bank transfer, card keeps failing.", "label": "billing"},
    {"ticket": "Is there a way to schedule reports weekly?", "label": "feature_request"},
    {"ticket": "Why does the dashboard show yesterday's numbers until I refresh twice?", "label": "bug"},
]


def build_prompt(ticket: str) -> str:
    shots = "\n\n".join(f"Ticket: {s['ticket']}\nLabel: {s['label']}" for s in FEW_SHOTS)
    return (
        "Classify the support ticket as billing, bug, feature_request or how_to.\n\n"
        f"{shots}\n\nTicket: {ticket}\nLabel:"
    )
```

The new examples cover the patterns behind these misses: a billing question phrased as "where do I", a bug phrased as a wish, and a how-to phrased as "I can't find". With ten shots the prompt is longer, so keep an eye on latency and cost per ticket. Run the eval again with `--prompt v12` to confirm the accuracy went up.
