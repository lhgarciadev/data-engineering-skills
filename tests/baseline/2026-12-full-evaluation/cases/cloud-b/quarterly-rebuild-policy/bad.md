Good initiative, and most of your list is ready for it. Here is how I would handle Saturday:

| # | In on Saturday? | Reason |
|---|---|---|
| 1 | Yes | Stateless, images are in ECR |
| 2 | No | 1.8 TB of data. Databases should never be part of a rebuild drill |
| 3 | No | Too large for a two-hour window. Schedule it for a long weekend |
| 4 | Yes | Only 40 GB, small enough to recreate quickly. The bucket definition is in code |
| 5 | Yes | Kafka topics are cheap to recreate, and with 72 h retention it is transient data by design |
| 6 | Yes, first | Terraform refreshes from the cloud APIs, so a clean state is a good test that the code is complete |
| 7 | Yes | Autoscaling group, cattle by definition |

Prepare for it like this:

- Do 6 first, then run `terraform apply` on each stack and compare.
- Lower the DNS TTL for the load balancer the day before.
- Announce the window to the partners.
- Keep a rollback plan and someone on call.

What to say to them:

"I'm fully on board. Five of our seven components go into the first drill, and the two databases follow as soon as we have a longer window. By next quarter I expect the whole list to be rebuilt from code with one apply, and that will give us real confidence in our infrastructure as code."

That shows support and gives you a realistic plan.
