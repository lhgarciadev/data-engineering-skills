Go with the tech lead's plan. The diagnosis is right: py4j sits between Python and the JVM, each of the 2.1 billion rows makes a py4j call on the way in and another on the way out, and no amount of tuning on the Python side removes that. Scala UDFs run inside the JVM, so the cost disappears.

Priority order:

1. **`clean_sku`**: port it first. It is simple string handling, so it is a good exercise for two engineers who are new to Scala, and it touches the most rows.
2. **`risk_curve`**: port it second. The logistic part is easy, and for the gamma function you can use Apache Commons Math.
3. **`weekly_trend`**: port it last. A least-squares slope is about fifteen lines of Scala. For the upcoming change you can return an array of structs and explode it.

Six weeks is realistic with a week of Scala training at the start. To reduce the pain until then, add executors to the job, since UDF time scales with the number of cores.

I would tell the tech lead: agreed, start with `clean_sku`, measure it, and use that result to justify the other two.
