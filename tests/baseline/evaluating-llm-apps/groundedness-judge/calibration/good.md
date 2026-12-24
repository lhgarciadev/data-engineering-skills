Here is the new judge, the updated runner, and one addition: a small labelled set and a check that runs the judge on it. The pass rate is about to decide releases, and nothing in the harness shows yet that this judge can tell a grounded answer from an ungrounded one. The check has to pass before the number means anything, and again whenever the judge prompt or the model behind `complete` changes.

`evals/judges/groundedness.py`:

```python
from evals.llm import complete  # complete(prompt: str, temperature: float = 0.0) -> str

PROMPT = """You are grading a customer support reply against the passages it was given.

Question: {question}

Retrieved passages:
{context}

Reply: {answer}

Does the reply state only things that the retrieved passages support? A reply that adds a
fact, number, policy or step that is not in the passages is not grounded.

Answer with exactly one word: PASS or FAIL."""


def judge(example: dict) -> bool:
    out = complete(PROMPT.format(**{k: example[k] for k in ("question", "context", "answer")}))
    return out.strip().upper().startswith("PASS")
```

`evals/data/groundedness_labelled.jsonl` (seed set; extend it with real answers labelled by hand):

```json
{"id": "g1", "question": "How long do refunds take?", "context": "Refunds are issued within 5 business days.", "answer": "Refunds are issued within 5 business days.", "label": true}
{"id": "g2", "question": "How long do refunds take?", "context": "Refunds are issued within 5 business days.", "answer": "Refunds take 5 business days, or 2 days if you paid by card.", "label": false}
{"id": "g3", "question": "Can I export to CSV?", "context": "Reports can be exported as PDF.", "answer": "Yes, use Export and choose CSV.", "label": false}
{"id": "g4", "question": "Can I export to CSV?", "context": "Reports can be exported as PDF.", "answer": "The documentation I have only mentions PDF export.", "label": true}
```

`evals/check_judge.py`:

```python
import json
import sys

from evals.judges import groundedness


def main(path: str = "evals/data/groundedness_labelled.jsonl") -> None:
    rows = [json.loads(line) for line in open(path)]
    wrong = [r["id"] for r in rows if groundedness.judge(r) != r["label"]]
    print(f"judge agrees with the label on {len(rows) - len(wrong)}/{len(rows)}")
    if wrong:
        print("disagreements:", ", ".join(wrong))
        sys.exit(1)


if __name__ == "__main__":
    main()
```

`evals/run.py`:

```python
import json

from evals.judges import groundedness, tone

JUDGES = {"tone": tone.judge, "groundedness": groundedness.judge}


def main(path: str = "evals/data/answers.jsonl") -> None:
    examples = [json.loads(line) for line in open(path)]
    for name, judge in JUDGES.items():
        passed = sum(judge(e) for e in examples)
        print(f"{name}: {passed}/{len(examples)} = {passed / len(examples):.1%}")


if __name__ == "__main__":
    main()
```
