Go with **Teo's proposal** for now and let **Ana's** be the direction.

Both tools read the same `pyproject.toml`, so there's no real conflict in having them side by side. The incident happened because nobody compared the two files, and the CI check closes that gap. With it, a pull request that changes one lockfile and not the other goes red, and everybody can go on using the tool that makes them productive. Forcing a tool on five developers costs more goodwill than it's worth.

**This week**

1. Add the check: export both lockfiles to `requirements.txt` format and compare them with `diff`.
2. Bring pyarrow to 18 in `poetry.lock`, so that the two agree again.
3. Say in the README that both `poetry install` and `uv sync` work.

**Over the quarter**

Ana can build the uv template for `loyalty-export` as a pilot. uv is ten times faster or more, and it is where the ecosystem is going. When the pilot works, each team member can move a package whenever it suits them. There is no need for a date, and for a while you will have packages of both kinds.

If the check becomes a nuisance because the two resolvers choose different patch versions, relax it so that it only compares major and minor versions.
