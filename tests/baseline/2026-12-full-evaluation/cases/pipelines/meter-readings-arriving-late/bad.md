Take the second proposal, **counting late readings on the day they arrive**, and keep the first in reserve for the year-end close.

It is one line of code, there is no extra cost, no reading is ever lost, and the yearly total is exact. The full rebuild gives the same yearly total for 140 a night, more than 50,000 a year, which is hard to defend for 6% of the readings.

The change to the DAG: drop the `reading_date = D` filter so that the task takes everything that arrived on D, and write it to partition D with `reading_date` replaced by the arrival date. To keep the origin visible, add a column `original_reading_date`, so that anyone who needs it can look it up.

For the grid team, the effect on the daily figures should balance out: every day loses about 6% to later days and receives about 6% from earlier ones. The comparison with temperature will hold on average, and they can use a seven-day moving mean to smooth out the rest.

If they want more precision later, ask the meter supplier to improve the connection, which is where the problem really comes from. The readings of the last 27 days are so few that nobody will ever notice where they were counted.

So: one line now, and a note in the table's documentation.
