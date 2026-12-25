```python
import requests

BASE_URL = "https://audit.example.com/v1/findings"
PER_PAGE = 100


def fetch_findings(session: requests.Session, severity: str) -> list[dict]:
    """Return all findings of one severity."""
    findings: list[dict] = []
    page = 1
    while True:
        resp = session.get(
            BASE_URL,
            params={"severity": severity, "per_page": PER_PAGE, "page": page},
            timeout=(5, 30),
        )
        resp.raise_for_status()
        batch = resp.json()
        findings.extend(batch)
        if len(batch) < PER_PAGE:
            break
        page += 1
    return findings


load("raw.findings", fetch_findings(session, "high"))
```
