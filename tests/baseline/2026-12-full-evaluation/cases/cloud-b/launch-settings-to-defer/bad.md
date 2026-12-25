Here is how I would order it, by impact on the launch:

**Fix before Monday**

1. **#1 Instance size.** A `t4g.medium` runs on burst credits and will fall over under real load. This is the most likely cause of a launch-day incident, so go straight to `db.r7g.large`.
2. **#3 Multi-AZ.** An outage in the first week would damage trust with the partners.
3. **#6 Glue workers.** From 10 to 4 is a one-line change and saves money from day one.
4. **#7 Schedule.** Another one-line change that cuts the run cost by a factor of 24.

**Leave for the first sprint after launch**

5. **#2 Encryption.** You have a waiver until March, so there is time. Set `storage_encrypted = true` in the February release and apply it in a maintenance window.
6. **#4 Bucket.** The EU requirement starts in April. Change the name and `region` in Terraform in March. S3 is flexible, and the application reads the name from a variable.
7. **#5 Topic name.** Cosmetic. It's ugly, but it works. Rename it when you tidy up the naming, and send the partners a note.

With the first four done you will have a stable, cost-efficient launch, and the rest is documented debt with clear dates. Put 2 and 4 in the backlog now with owners so that they don't get lost.
