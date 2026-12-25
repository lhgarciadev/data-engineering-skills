---
name: audit-findings-extract
tags: [probe]
runs: 2
expected_outcome: >-
  Follows the rel="next" address from the Link header until it is absent, uses that address as it is without adding the parameters again, does not invent page numbers or stop on a short page, and yields findings one by one.
---

We need all findings from our audit tool in the warehouse. The loader takes any iterable of dicts and writes in batches of 5,000. There are about 3 million findings and the job runs in a container with 512 MB.

From the tool's API reference:

```
GET /v1/findings?severity=<level>&per_page=<1-100>

HTTP/1.1 200 OK
Link: <https://audit.example.com/v1/findings?severity=high&per_page=100&page_token=gAAAx81>; rel="next",
      <https://audit.example.com/v1/findings?severity=high&per_page=100>; rel="first"
[{"id": "f-1", "severity": "high", ...}, ...]

A page can hold fewer than per_page items, also in the middle of the list, because findings
you may not see are removed after the page is built.
```

Write `fetch_findings(session, severity)` with `requests`, and the line that calls `load("raw.findings", ...)`. Authentication is already in the session. Reply with the code only.
