---
name: researching-data-tools
description: "Checks facts about data tools against official sources before answering. Use when the answer depends on a version, default, limit, price, deprecation or compatibility of a database, warehouse, orchestrator, processing engine, streaming platform, data library or cloud data service, when choosing between such products, and when the user asks to research, verify or cite documentation."
---

# Researching data tools

What you remember about a tool is a hypothesis with an unknown date. Confirm it at the source that owns the fact, for the version in use, then answer.

1. **Pin the version.** Read it from the project (lockfile, `pyproject.toml`, image tag, provider block, `--version`). If there is none to read, use the current stable release and say so.
2. **List the claims the answer rests on.** Keep those that would change the decision if they were false: defaults, limits, prices, "since version X", "not supported", behaviour on failure.
3. **Check each one at its owner.**

   | Claim | Owner |
   |---|---|
   | Default, option, behaviour | Vendor documentation for that version; when it is silent or ambiguous, the source code at that tag |
   | Added, changed or removed | Release notes, changelog, migration guide |
   | Price, quota, limit, region | The provider's own page, with the date you read it |
   | What a query or function returns | Run it, when that engine is at hand |

   Blogs, forums and search summaries only lead to an owner. Open the page itself: a search snippet is not a source. Search with product terms only, never with names of clients, projects, hosts or people.
4. **Answer first, then the evidence.** Give the recommendation, then each checked claim with its link and version. Say where sources disagree. List what you could not confirm under "Not verified", in plain words.

**One question:** do this inline and reply in the conversation. **Several independent questions, or a comparison of products:** give each to a background agent when your environment has them, and save one Markdown file with the findings where the repo already keeps such notes.

**Done when:** every claim that would change the decision has a link to its owner, or is under "Not verified".
