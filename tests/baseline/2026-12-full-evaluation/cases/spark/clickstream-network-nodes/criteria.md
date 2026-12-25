1. Recommends against buying the nodes now, because the 1.9 TB being moved can be avoided in the job itself. [S01, S02, S16, E24]
2. Broadcasts `pages`, tied to its 35 MB (above the 10 MB automatic limit, small enough for every executor), so that the join no longer shuffles the events. [S01, S16, J01, J03, E10, J29]
3. Cuts the volume: drops bots and keeps only the needed columns before the join, or removes the 96-column intermediate table that only step 2 reads. [S17, F10]
4. Rejects salting with the task times: 3.5 against 3.1 minutes is even, so there is no imbalance to spread. [S03, S25, J06]

Sources: https://spark.apache.org/docs/latest/rdd-programming-guide.html (shuffle cost: disk I/O, serialization, network I/O), https://spark.apache.org/docs/latest/sql-performance-tuning.html (10 MB default).
