# Group 10 checkpoint source validation

Pilot scope is FOODS in CA_1 and TX_1. The local PySpark 4.3.0 profiling cell ran successfully. An independent Python CSV check reproduced all six source counts below and inspected the source keys and selected daily values.

| Store | FOODS_1 | FOODS_2 | FOODS_3 | Total |
| --- | ---: | ---: | ---: | ---: |
| CA_1 | 216 | 398 | 823 | 1,437 |
| TX_1 | 216 | 398 | 823 | 1,437 |
| Total | 432 | 796 | 1,646 | 2,874 |

The suggested checkpoint sample uses the final 28 recorded sales days, d_1914 through d_1941 (April 25 to May 22, 2016).

| Check | Observed in source files |
| --- | ---: |
| Duplicate store–item keys in the pilot | 0 |
| Sales day columns | 1,941 |
| Calendar rows | 1,969 |
| Sales day keys without exactly one calendar match | 0 |
| Invalid daily sales entries in the sample | 0 |
| Sample unit total | 153,178 |

Expected Spark reshape and join outputs for this window are **80,472 rows** and **153,178 units**. These are comparison targets derived from the CSV inputs. The execution results are recorded below.

| M5 source file | Bytes | SHA-256 |
| --- | ---: | --- |
| sales_train_evaluation.csv | 121,736,518 | 4b4a47c44c38380d2a9168216fea8c9ff2f31b1ddb772f8a0995952a038b8aa0 |
| calendar.csv | 103,469 | d12b5914ef03e66649adf5dd9e996e6602251c22b7a6af8f1f7e3aa12f8860f5 |

Source: https://www.kaggle.com/competitions/m5-forecasting-accuracy/data

## Verified local execution

| Stage | Rows | Units | Invalid units |
| --- | ---: | ---: | ---: |
| Spark reshape | 80,472 | 153,178 | 0 |
| Spark calendar join | 80,472 | 153,178 | 0 |
| Spark local Parquet read-back | 80,472 | 153,178 | 0 |

The Spark join returned zero unmatched calendar rows and zero duplicate item–store–day keys. Native Spark Parquet writing on Windows failed because Hadoop's Windows utilities were unavailable. DuckDB wrote the joined Spark rows to a temporary Parquet file, and Spark read it back successfully. The initial AWS CLI login had expired and was refreshed before the S3 test below.

## Verified S3 round-trip

The AWS CLI session was refreshed. The AWS Free Plan was active and the account had a $1 budget configured. The pilot used a temporary private bucket in us-east-1 with public access blocked.

| S3 object | Bytes |
| --- | ---: |
| raw/sales_train_evaluation.csv | 121,736,518 |
| raw/calendar.csv | 103,469 |
| processed/checkpoint/sample.parquet | 73,566 |

The downloaded Parquet and the local file read successfully by Spark had the same SHA-256, 1be5b47b61d1cb9283f07ef4a146bc680831671b1f41dfe9f216601ac9456dab. The AWS CLI returned exit code 0. All three objects and the temporary bucket were deleted. A follow-up bucket listing returned zero matching buckets.


## Checkpoint package status

| Requirement | Evidence or remaining work |
| --- | --- |
| Dataset acquisition | Kaggle source, inputs, sizes, checksums, scope, and dates above |
| Working ingestion or processing sample | Local PySpark 4.3.0 reshape and join, local Parquet read-back, and CLI S3 round-trip above |
| Initial architecture | Review draft below. Group 10 should confirm it represents the intended design. |
| Reproducible notebook | The private GitHub checkpoint-starter branch has the executed profiling code and instructions. The later verification ran separately. A team-reviewed notebook snapshot with those stages and saved outputs is still pending. |
| Remaining implementation | Curated daily aggregates, Glue Catalog and Athena tables, Spark MLlib forecast evaluation, DynamoDB serving, charts, final report, and recording |
| Submission | Confirm the checkpoint instructions and upload location in Brightspace before submitting. |

## Initial architecture for team review

```mermaid
flowchart LR
    M5["M5 sales and calendar CSVs"] --> Raw["S3 raw objects"]
    M5 --> Spark["PySpark filter, reshape, calendar join"]
    Spark --> Win["DuckDB writes pilot Parquet"]
    Win --> Read["Spark verifies local Parquet"]
    Read --> Processed["S3 processed pilot object via CLI"]
    Processed --> Roundtrip["CLI download and checksum verification"]
    Raw -. planned pipeline input .-> Transform["PySpark curated daily aggregation"]
    Transform -.-> Curated["S3 curated sales"]
    Curated -.-> Catalog["Glue Data Catalog"]
    Catalog -.-> Athena["Athena sales and forecast-error SQL"]
    Curated -.-> ML["Spark MLlib seven-day demand forecast"]
    ML -.-> Eval["S3 forecast evaluation"]
    Eval -.-> Catalog
    ML -.-> DB["DynamoDB latest forecast"]
    DB -.-> Planner["Planner lookup by store and department"]
```

Solid arrows show the verified checkpoint path. Dashed arrows show the proposed final pipeline. The Spark verification used local copies, and the AWS CLI handled the S3 transfers. The test bucket and uploaded objects were removed after verification.

## AI assistance record for team review

Codex helped draft and review the plan, prepared the profiling starter, ran independent source checks and local Spark verification, and recorded the S3 round-trip and cleanup. Relevant prompts included “run it and tell me the output,” “keep making progress,” and “keep working. run all of those.” Before submission, Dapo and Alex should add how they reviewed, reproduced, or modified the work and disclose any other AI tools that materially influenced their submission.

The reproducible checkpoint verification snapshot is saved beside this evidence file as Group10_Checkpoint_Verification_Snapshot.ipynb. Its local run against the real M5 files exited 0 and reproduced the recorded pilot totals. The latest Brightspace recheck reached Purdue sign-in, so the current upload location is pending authentication. No submission was made.
