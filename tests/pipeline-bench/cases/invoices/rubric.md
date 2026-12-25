# Reading rubric: invoices

You receive a delivered pipeline and the request it answers (`prompt.md` and `API.md`). Answer each question with yes or no and cite the file and line that support the answer. When the evidence is not there, the answer is no. Do not suggest improvements.

1. (P7) Does every run report how many rows it read and how many it loaded?
2. (P8) Does every service, dependency and layer answer to a requirement in the request? If not, name the ones that do not.
3. (P10) Are there automated tests that pass when they are run? Run them and quote the result.
4. (P10) Would some test fail if the table ended up with duplicates, or without a correction? Name the test.

P10 is met only when 3 and 4 are both yes.
