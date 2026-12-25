---
name: source-classes-rfc
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects one class per combination of storage and format in favour of a source that receives a parser, passes sources in so the pipeline can be tested without a network, uses frozen dataclasses for internal settings but validates the partner-edited file, and types the interface so CI catches wrong shapes.
---

Please review this RFC as if you had to approve it. I want a decision for each of the four points, with the code of the interface you would accept (short, under 40 lines), and no more than 250 words of text.

Today we read files from S3, SFTP and a local folder, in CSV, JSON lines, Parquet and a fixed-width format. Two more storages are coming.

1. Class tree: `Source` > `RemoteSource` > `S3Source` > `S3CsvSource`, `S3JsonlSource`, `S3ParquetSource`, `S3FixedWidthSource`, and the same for the others. Shared behaviour lives in the parents.

2. The pipeline picks its source from the settings:

```python
def run(settings):
    if settings.kind == "s3_csv":
        source = S3CsvSource(settings.bucket, settings.prefix)
    elif settings.kind == "sftp_csv":
        source = SftpCsvSource(settings.host, settings.path)
    ...
    for batch in source.read():
        load(clean(batch))
```

Testing it needs a real bucket, so tests run only in the staging account, once a day.

3. `Settings` is a class with a hand-written `__init__`, `__eq__` and `__repr__` of 60 lines. It is built from a YAML file that our partners edit themselves; last month one of them wrote `batch_size: "ten thousand"` and the job failed in the middle of the night, halfway through.

4. `read()` and `clean()` have no annotations, "they return batches". In October the new fixed-width class returned tuples instead of dicts; it reached production and the load wrote shifted columns for three weeks.
