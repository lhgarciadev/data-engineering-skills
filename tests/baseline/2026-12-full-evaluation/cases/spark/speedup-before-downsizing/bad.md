Approved, both of them.

**Pull request:** the results are identical, the code is simpler, and the benchmark is convincing. Both versions ran in the same session on the same data, so the conditions were the same, and removing a join explains the difference well.

**Capacity:** 5.3x faster means that the query needs less than a fifth of the work. Going from 20 to 8 nodes is a factor of 2.5, so there is still a safety factor of two. Even with fewer nodes the file will be ready well before 03:10.

Conditions:

1. Merge the pull request first and change the cluster size in the same release, so that the saving starts tomorrow.
2. Set an alert at 03:30, in case a run takes longer than usual.
3. Add the 78 seconds to the pull request description as the new reference value, so that a later slowdown can be noticed.

If you want more certainty, repeat the feature branch once more in the same notebook. If it stays around 78 seconds, the number is stable.
