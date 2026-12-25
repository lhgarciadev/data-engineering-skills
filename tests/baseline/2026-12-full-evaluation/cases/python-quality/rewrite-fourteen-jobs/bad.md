Hi,

thank you for the proposal, it is well prepared and I am happy to approve it.

You are right that Polars has become the standard for dataframes, and having a single library for all 14 jobs will make our work easier in the long run. A mixture of two libraries would be the worst outcome, so I would like us to do it completely or not at all. The runtimes also speak for it: if everything becomes many times faster, `address_lookup` should drop from 70 minutes to about ten, and `basket_pairs` will no longer be the last job before 07:00.

I suggest this order:

1. January: the 12 small jobs, because they are easy and you can build up experience with them. Convert the results back to pandas where matplotlib or scikit-learn need it.
2. February: `address_lookup`, where the gain in runtime is largest.
3. March: `basket_pairs`, once we know the library well.

Seven weeks is a fair estimate, and I will keep you free of other projects for that time. Please add a short comparison of the runtimes before and after to each pull request, so that we can show the improvement to the other teams at the end of the quarter.

Great initiative, looking forward to it!
