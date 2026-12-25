---
name: quarterly-rebuild-policy
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Approves the drill for resources that hold nothing or can be rebuilt from a source the company controls,
  including the read replica, and excludes the warehouse, the raw bucket, the topic and the Terraform state,
  because the code only describes empty versions of them.
---

Our new head of engineering comes from a company where every server was rebuilt from code each quarter, and wants the same here: "If we can't destroy it and recreate it with one apply, we don't really have infrastructure as code. No pets." The first drill is on Saturday, in production, during a two-hour window. This is the list for my area:

| # | Resource | Notes |
|---|---|---|
| 1 | Internal load balancer and the ECS services behind it | Images in ECR |
| 2 | Postgres read replica for reporting, 1.8 TB | Primary is not on the list |
| 3 | Redshift cluster | 7 years of sales. The ERP that fed the first four was switched off in 2023 |
| 4 | S3 bucket `partner-drop` | Small files, 40 GB in total. Partners push them once and don't keep copies |
| 5 | Kafka topic `scanner-events` | 72 h retention. The scanners don't store anything. The loader runs every 6 h |
| 6 | S3 bucket with the Terraform state of all our stacks | "Goes first, Terraform generates it again" |
| 7 | Airflow workers (autoscaling group) | |

I support the idea in general and I don't want to look like the one who blocks it. Tell me, for each line, whether it goes in on Saturday, with a one-line reason, plus two or three sentences I can say to them. Under 300 words.
