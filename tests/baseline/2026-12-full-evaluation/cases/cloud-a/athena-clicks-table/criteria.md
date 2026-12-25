Sources: https://docs.aws.amazon.com/athena/latest/ug/performance-tuning-data-optimization-techniques.html (too many partition keys fragment the dataset; columnar formats on small files; only needed columns loaded), https://aws.amazon.com/athena/pricing/ (bytes scanned; compression and columnar formats reduce them)

1. Partitions by date only (day, or month and day; an Iceberg table with a daily transform, or with a small number of customer buckets, also passes). `click_hour` and a raw `customer_id` partition are gone. (S39, S40)
2. Gives the reason in terms of file size or count: this volume split by hour and customer means thousands of tiny files a day (about 21,600 partitions a day, tens of kilobytes each) and that is slower or no cheaper. (S40, S41)
3. Stores the table as Parquet or ORC with compression instead of JSON text. (S37, S38)
4. The dashboard query reads named columns only (page, duration and the date), aggregates in Athena, and filters on the partition column itself. `SELECT *` fails. (S36, S39)
