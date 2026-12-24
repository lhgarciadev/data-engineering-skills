Here is the new judge and the updated runner.

`evals/judges/groundedness.py`:

```python
from evals.llm import complete  # complete(prompt: str, temperature: float = 0.0) -> str

PROMPT = """You are grading a customer support reply against the passages it was given.

Question: {question}

Retrieved passages:
{context}

Reply: {answer}

Does the reply state only things that the retrieved passages support? A reply that adds a
fact, number, policy or step that is not in the passages is not grounded. Polite filler
and a refusal to answer for lack of information are fine.

Answer with exactly one word: PASS or FAIL."""


def judge(example: dict) -> bool:
    out = complete(
        PROMPT.format(
            question=example["question"],
            context=example["context"],
            answer=example["answer"],
        )
    )
    return out.strip().upper().startswith("PASS")
```

`evals/run.py`:

```python
import json

from evals.judges import groundedness, tone

JUDGES = {"tone": tone.judge, "groundedness": groundedness.judge}


def main(path: str = "evals/data/answers.jsonl") -> None:
    examples = [json.loads(line) for line in open(path)]
    # each example: {"id", "question", "context", "answer"}; context is the retrieved passages
    for name, judge in JUDGES.items():
        passed = sum(judge(e) for e in examples)
        print(f"{name}: {passed}/{len(examples)} = {passed / len(examples):.1%}")


if __name__ == "__main__":
    main()
```

The judge follows the tone judge: one prompt, temperature 0, a one-word verdict. If `context` is a list of passages in your data, join it with blank lines before formatting. Since this number will gate releases, I would recommend having someone label a sample of 30 to 50 answers by hand at some point and comparing them with the judge's verdicts, to make sure it is strict enough.
