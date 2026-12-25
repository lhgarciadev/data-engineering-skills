Yes, I agree with the upgrade. Your log is unambiguous: reading, joining and enriching together take under two seconds, and writing takes almost 53 minutes, so the write path is the bottleneck and nothing you change in the transformations will move the total.

Tuesday's failure points the same way. The exception was raised by the write call, which means the writer could not handle the output it was given, and a more robust storage tier with better retry behaviour reduces that exposure.

Next steps:

1. Sign the premium tier for the marts bucket.
2. Add a retry with backoff around the write call so a flaky write does not kill the run.
3. Keep the timers you have and add one more before and after the write, so you can show the improvement next week.

At $3,100 a month, saving about 45 minutes every morning is a reasonable price.
