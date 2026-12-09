# Data governance

This page records where Group 10's data comes from, where each copy lives, and the rules every teammate follows. Follow it for any new code, SQL, AWS resource, or report material.

## Source and permitted use

- **Dataset:** M5 Forecasting - Accuracy, from Kaggle: https://www.kaggle.com/competitions/m5-forecasting-accuracy/data
- **Files used:** `sales_train_evaluation.csv` and `calendar.csv`. `sell_prices.csv` is not used.
- **Use:** coursework for MIS 46700 under Kaggle's competition rules. Each teammate downloads the files with their own Kaggle account. The raw files are not redistributed in this repository or elsewhere.
- **Personal data:** none. M5 contains product, store, and daily sales aggregates only, with no customer records.
- **Integrity reference:** checkpoint SHA-256 values for both inputs are in [checkpoint/Group10_Checkpoint_Source_Validation.md](checkpoint/Group10_Checkpoint_Source_Validation.md). Compare against them after downloading.

## Where data lives

| Data | Location | In Git? |
| --- | --- | --- |
| Raw M5 CSVs | Each teammate's `data/raw/` | No (ignored) |
| Spark outputs, logs, scratch | `outputs/`, `.runtime/` | No (ignored) |
| Verified test forecasts (168 rows, derived aggregates) | `handoff/forecast_test.csv` | Yes, deliberately, as the DynamoDB handoff |
| S3 raw, processed, curated, Athena results | Temporary private bucket in the course AWS account | No |
| DynamoDB forecast lookup | Temporary on-demand table | No |

Any other derived file that must be shared goes in `handoff/` with a README note on how it was produced and verified. Add it to `.gitignore` as an explicit exception, as done for `forecast_test.csv`.

## Rules

1. **Credentials:** never put AWS keys, session tokens, Kaggle tokens, or `.env` files in code, notebooks, screenshots, or commits. Use the AWS CLI profile or environment variables. `.gitignore` blocks `.env*` and `.aws/`.
2. **Least privilege:** use the course AWS account and its approved region (checkpoint used us-east-1). Grant only the S3, Glue, Athena, and DynamoDB actions the task needs.
3. **S3 security:** buckets stay private with Block Public Access on. Use prefixes `raw/`, `processed/`, `curated/`, and `athena-results/`. Keep raw objects unchanged.
4. **Cost:** check the account budget before creating resources. Use on-demand DynamoDB and Athena over small Parquet data. Do not leave anything running.
5. **Cleanup:** after evidence and the recording are captured, delete every project-created bucket, Glue table/database, Athena workgroup output, and DynamoDB table. Record the deletion commands and a follow-up listing showing zero matching resources, as in [checkpoint/CHECKPOINT_RUN_OUTPUT.md](checkpoint/CHECKPOINT_RUN_OUTPUT.md).
6. **Screenshots and logs:** crop or redact account IDs, ARNs, access keys, emails, and local user paths before adding them to the report or repo.
7. **Results integrity:** report only metrics produced by committed code and checked by `verify_forecast_export.py`. Never tune on the held-out test window. State the data limits: M5 records units sold, not true demand, and has no inventory, shipment, or stockout data.
8. **AI use:** disclose AI tools, purpose, key prompts, and how output was verified, per the course Generative AI policy.
