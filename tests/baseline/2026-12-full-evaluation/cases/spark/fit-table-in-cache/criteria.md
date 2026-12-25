1. Corrects the capacity: with the defaults only about 60% of the heap after a 300 MB reserve is available, which is about 4.6 GB for each executor and roughly 90 GB in total (85 to 96 GB accepted), so 130 GB does not fit. [M01, M03]
2. Says that the joins use that same memory and can push cached blocks out, down to a protected share of about half (roughly 46 GB). [M01, M02, M04, F05]
3. Says what happens to the rest: with a DataFrame's default `persist()` it goes to local disk and is read from there, so the run gets slower than promised and does not fail for that reason. [F03, M05]
4. Decides against going ahead as planned and gives a concrete alternative tied to the request: cache only the 8 to 11 columns that the joins use, or state the cluster size that 130 GB plus the joins would need. [F10, M14]

Sources: https://spark.apache.org/docs/latest/tuning.html and https://spark.apache.org/docs/latest/configuration.html (0.6, 0.5, 300 MB). Default DataFrame level read from `storageLevel` on 4.3.0: disk, memory, deserialized.
