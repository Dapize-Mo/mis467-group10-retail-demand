# Checkpoint 1 evidence

Use this checklist with the current Brightspace instructions. Fill it from the real run.

## Run record

- Source files, retrieval date, sizes and selected store, category and day range
- Notebook commit, runtime and Spark version, and AWS region if used
- Initial architecture diagram and remaining tasks
- Raw S3 listing, processed Parquet listing and read-back output when available

## Data quality results

| Check | Expected | Actual | Pass/fail |
| --- | --- | --- | --- |
| Reshaped rows | Filtered source rows × selected day columns | | |
| Duplicate item–store–day keys | 0 | | |
| Missing or invalid unit values | 0 | | |
| Rows with no calendar match | 0 | | |
| Joined rows | Reshaped row count | | |
| Units after reshape and join | Units in the selected source cells | | |
| Parquet read-back rows | Joined row count | | |

Capture the successful notebook cells and any cloud listings used as evidence. Keep credentials and account-sensitive details out of screenshots. Record each screenshot’s purpose and the run it comes from.

## Team review

Explain the pilot scope, the reshape, how the join was checked, and what remains for Athena, MLlib and DynamoDB. Record the AI tools used, their purpose, relevant prompts and how the team verified or modified the output. Verify the current checkpoint upload location before submitting.
