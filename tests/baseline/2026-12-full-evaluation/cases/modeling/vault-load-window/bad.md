**Recommendation: the larger warehouse, with hash keys as a later improvement.**

Your lead has a point. Hash keys are another way of generating a surrogate key, and integers are the better choice for joins: they are compact, and studies show that joins on text keys are 30 to 40% slower. With a satellite of 2.4 billion rows you would feel that in every query. Five weeks for two engineers is also a lot of work for a change that users don't see.

The larger warehouse has clear advantages:

- It can be done today with one parameter, and undone just as easily.
- It already saves 40 minutes in the test.
- USD 6,000 a month is less than the cost of the two engineers for five weeks.

To close the remaining gap to 180 minutes:

1. Go up one more size for the satellite step only, since it is the longest one.
2. Move the start of the run forward by 45 minutes.
3. Cluster the hubs by business key so that the id lookups are quicker.

For the nine new sources, add them in groups of three and measure the window after each group. If the time keeps growing, we can look at hash keys again next year. As both kinds of key identify the same rows, we can switch at any moment, table by table, without having to decide anything now.

For Friday I would show the 265 and 225 minute runs, the monthly cost, and the plan for the remaining minutes. It is the option with the lowest risk.
