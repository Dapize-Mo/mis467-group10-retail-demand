## Independent Python verification

Run `python verify_full_history.py <directory containing both M5 CSVs>`. The verification exited 0.

```text
Daily totals: 11,646
Units: 9,312,215
Validation forecasts: 168
MAE: 90.92
RMSE: 134.01
```

## S3 CLI output excerpt from the checkpoint run

Object keys and byte counts returned by `list-objects-v2`:

```text
processed/checkpoint/sample.parquet  73566
raw/calendar.csv  103469
raw/sales_train_evaluation.csv  121736518
Local and downloaded SHA256 match: 1BE5B47B61D1CB9283F07EF4A146BC680831671B1F41DFE9F216601AC9456DAB
0
Cleanup completed. The preceding count is the number of matching buckets in the account.
```

The listing is condensed. The checksum and cleanup lines are from the recorded terminal output.
