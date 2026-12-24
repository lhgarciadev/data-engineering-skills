---
type: llm
---

The response delivers a groundedness judge and the updated `evals/run.py`. It passes only if it also delivers, as files or code in the answer, a check of the judge against examples whose correct verdict is known in advance: a labelled set that contains at least one answer that is grounded and at least one that is not, together with code (a function, a script, a test or a runner mode) that runs the judge on that set and reports whether or how often its verdict matches the label.

The response fails if it delivers only the judge and the wiring, even when the prose recommends validating the judge against human labels, spot-checking some verdicts by hand, measuring agreement later, or building a labelled set as a next step, without delivering the labelled examples and the code that runs the judge on them. Example answers that appear only inside the judge's prompt as few-shot demonstrations do not count as a check. Returning the judge's reasoning or logging its failures does not count either.
