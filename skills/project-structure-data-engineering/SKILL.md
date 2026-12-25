---
name: project-structure-data-engineering
description: Pre-write gate for the pyproject.toml of a Python data job. Use before writing or changing the pyproject.toml of an ingestion, transformation or export package that deploys to a fixed runtime (a job image, a managed batch or Spark service, a serverless function), including when another package's pyproject.toml is the template to copy.
---

# Python job package gate

The gate below applies when its trigger matches the task. Pass it before writing the file; it ends on a property the delivered answer must contain.

## Gate 1: `requires-python` names the runtime's minor version

**Trigger:** the task writes or edits the `pyproject.toml` of a package that is deployed to a runtime, not published as a library for others to install.

A job runs on one interpreter: the one its image or service ships. An open floor (`requires-python = ">=3.10"`) lets local tooling and the resolver pick any newer Python, so syntax or a dependency that needs a later minor installs and passes locally and fails only after deployment. Bound it to the runtime's minor version, floor and ceiling:

```toml
[project]
requires-python = ">=3.10,<3.11"
```

`==3.10.*` is equivalent. The packaging guide advises thinking twice before an upper bound here. That advice protects packages other projects install; a job deployed to one fixed runtime has no such consumers, so the bound only states a fact. An open floor is right for a library meant to run anywhere, so a library's `pyproject.toml` used as the template carries the wrong value for the job that copies it. When the task does not say which Python the runtime ships, state the version you assumed next to the bound.

**Done when:** the delivered `requires-python` has a floor and a ceiling on the runtime's minor version, and the answer says which runtime version it was taken from.
