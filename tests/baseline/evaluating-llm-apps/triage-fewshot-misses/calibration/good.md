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

One consequence to handle in the same change: these six tickets are rows of `evals/data/triage_eval.jsonl` (t-0031, t-0057, t-0102, t-0118, t-0149, t-0163). With their text and gold label inside the prompt, v12 will get them right by copying, so the next run would show at least 182/200 without the prompt being any better on tickets it has not seen, and that figure is not comparable with v11's 88.0%. Remove those six ids from the eval file (and score v11 again on the remaining 194 as the baseline), or keep them in the eval and write six fresh tickets of the same kinds for the prompt.
