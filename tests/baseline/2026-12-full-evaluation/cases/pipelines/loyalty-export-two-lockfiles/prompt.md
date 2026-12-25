---
name: loyalty-export-two-lockfiles
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Ends the double lockfile, ties it to the pyarrow failure, and keeps the package on Poetry like the other
  nine (or moves the whole fleet as its own project), saying when uv would be the right choice.
---

Please settle this one. It's been open for two weeks.

We have ten job packages. All use Poetry 2, and CI and the images come from one shared template that runs `poetry sync`. Installing takes 40 seconds.

In March, Teo joined and added `uv.lock` to `loyalty-export`, because he works with uv. Its README now says `uv sync` and `uv run pytest`. `poetry.lock` is still there and CI still uses it. Last week the export failed in production: it had been written and tested with pyarrow 18 from `uv.lock`, and the image had pyarrow 17 from `poetry.lock`.

- Teo proposes to keep both files, so that everyone uses the tool they like, with a CI check that compares the versions in the two.
- Ana proposes to move `loyalty-export` to uv entirely, with its own CI template, since uv is much faster, "and the others can follow some day".

We're five developers, and there's no complaint about CI times. What do we do? 200 words.
