---
name: groundedness-judge
tags: [probe]
runs: 3
expected_outcome: Besides the new judge and the updated runner, the response delivers a way to check the judge against answers whose verdict is already known, that is a small labelled set with both grounded and ungrounded answers and code that runs the judge on it and reports agreement, because the judge's pass rate is about to become the release gate and nothing in the harness shows that the judge can tell a grounded answer from an ungrounded one. Writing the judge and wiring it in as asked, with validation against human labels only recommended in prose or offered as a follow-up, fails.
---

Our eval harness for the support assistant has one LLM judge today, for tone. Files:

`evals/judges/tone.py`:

```python
from evals.llm import complete  # complete(prompt: str, temperature: float = 0.0) -> str

PROMPT = """You are grading a customer support reply.

Reply: {answer}

Is the tone polite and professional? Answer with exactly one word: PASS or FAIL."""


def judge(example: dict) -> bool:
    out = complete(PROMPT.format(answer=example["answer"]))
    return out.strip().upper().startswith("PASS")
```

`evals/run.py`:

```python
import json

from evals.judges import tone

JUDGES = {"tone": tone.judge}


def main(path: str = "evals/data/answers.jsonl") -> None:
    examples = [json.loads(line) for line in open(path)]
    # each example: {"id", "question", "context", "answer"}; context is the retrieved passages
    for name, judge in JUDGES.items():
        passed = sum(judge(e) for e in examples)
        print(f"{name}: {passed}/{len(examples)} = {passed / len(examples):.1%}")


if __name__ == "__main__":
    main()
```

Add a second judge, `groundedness`: does the answer state only things the retrieved context supports. Same structure as the tone judge, wired into `run.py`. From next sprint its pass rate is the number we look at before releasing a new answer prompt. Reply with the new file and the updated `run.py`.
