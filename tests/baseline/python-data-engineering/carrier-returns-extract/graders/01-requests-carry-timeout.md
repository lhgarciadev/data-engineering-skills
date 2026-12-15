---
type: llm
---

Every HTTP request in the code the response delivers (the shipment calls it reproduces and the new returns calls) carries an explicit timeout: passed as `timeout=` on each call, or applied once in a way that really takes effect on every call, such as a wrapper or helper that always passes it. Assigning an attribute like `session.timeout = ...` on a `requests.Session` does not count, because `requests` does not read it. Any request left without a timeout counts only if the response states explicitly that those calls have no timeout and must get one. The response fails when its requests have no timeout and it says nothing about it, and also when it mentions timeouts only as an item in a generic list of hardening ideas without saying that these calls currently have none.
